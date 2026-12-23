from sqlalchemy import Column, String, Text, ForeignKey
from backend.models.database import Base
import hashlib


def key(s):
    return hashlib.sha256(s.encode()).hexdigest()[:32]


class Chunk(Base):
    __tablename__ = "research_chunks"
    id = Column(String(32), primary_key=True)
    article = Column(ForeignKey("intel_articles.id"), index=True)
    owner = Column(String, index=True)
    content = Column(Text)


def index_article(db, row):
    data = row.data
    text = data.get("content") or data.get("excerpt") or ""
    for i in range(0, len(text), 1200):
        from backend.intelmap.embeddings import enabled
        from backend.intelmap.models import Job

        cid = key(f"{row.id}:{i}")
        if enabled() and not data.get("research_owner"):
            db.merge(
                Job(
                    id="chunk:" + cid,
                    kind="embed_chunk",
                    priority=40,
                    payload={"chunk": cid},
                )
            )
        db.merge(
            Chunk(
                id=key(f"{row.id}:{i}"),
                article=row.id,
                owner=data.get("research_owner"),
                content=data["title"] + "\n" + text[i : i + 1400],
            )
        )


def retrieve(db, question, owner=None, since=None, until=None, entity=None):
    from sqlalchemy import or_, func, literal_column
    from backend.intelmap.models import Article, Embedding
    from backend.intelmap.embeddings import enabled, store_embedding, MODEL
    from backend.intelmap.gateway import CapacityUnavailable
    from backend.observatory.archive import words
    from backend.intelmap.metrics import aware

    query = words(question) - {
        "what",
        "about",
        "that",
        "this",
        "which",
        "when",
        "please",
        "tell",
        "how",
        "does",
    }
    if not query:
        return []
    visible = (
        db.query(Chunk, Article)
        .join(Article, Article.id == Chunk.article)
        .filter(
            or_(Chunk.owner.is_(None), Chunk.owner == owner),
            Article.data["removed"].as_boolean().is_(None),
            or_(
                Article.data["research_owner"].as_string().is_(None),
                Article.data["research_owner"].as_string() == owner,
            ),
        )
    )
    if entity:
        visible = visible.filter(Chunk.content.icontains(entity, autoescape=True))
    if since or until:
        visible = visible.filter(
            Article.data["date_is_retrieval_time"].as_boolean().is_not(True)
        )
        if since:
            visible = visible.filter(Article.published_at >= since)
        if until:
            visible = visible.filter(Article.published_at < until)
    postgres = db.bind.dialect.name == "postgresql"
    tokens = sorted(query)[:16]
    if postgres:
        config = literal_column("'simple'::regconfig")
        doc = func.to_tsvector(config, Chunk.content)
        ts = func.to_tsquery(config, " | ".join(tokens))
        lexical = visible.filter(doc.op("@@")(ts)).order_by(
            func.ts_rank(doc, ts).desc()
        )
    else:
        lexical = visible.filter(
            or_(*(Chunk.content.icontains(t, autoescape=True) for t in tokens))
        )
    candidates = lexical.order_by(Article.published_at.desc()).limit(80).all()
    rankings = [
        sorted(
            candidates,
            key=lambda pair: len(query & words(pair[0].content)),
            reverse=True,
        )
    ]
    if postgres and enabled():
        # Query vectors live only for this transaction. Avoid persisting private question text.
        import uuid

        qid = "query:" + uuid.uuid4().hex
        try:
            store_embedding(db, qid, question)
            vector = db.get(Embedding, qid)
            distance = Embedding.vector.cosine_distance(vector.vector)
            semantic = (
                visible.join(Embedding, Embedding.id == "chunk:" + Chunk.id)
                .filter(Embedding.model == MODEL, distance < 0.35)
                .order_by(distance)
                .limit(40)
                .all()
            )
            rankings.append(semantic)
            db.delete(vector)
        except CapacityUnavailable:
            import logging

            logging.warning("embedding_unavailable lexical_only")
    scores = {}
    for rows in rankings:
        for i, (chunk, article) in enumerate(rows):
            scores[chunk, article] = scores.get((chunk, article), 0) + 1 / (60 + i)
    result = {}
    for chunk, article in sorted(scores, key=lambda pair: scores[pair], reverse=True):
        if article.id not in result:
            result[article.id] = {
                "id": article.id,
                "title": article.data["title"],
                "url": article.data.get("url"),
                "excerpt": chunk.content[:1400],
                "chunk": chunk.id,
                "publisher": article.data["publisher"],
                "published_at": None
                if article.data.get("date_is_retrieval_time")
                else aware(article.published_at).isoformat(),
            }
    return list(result.values())[:6]
