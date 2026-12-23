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
        db.merge(
            Chunk(
                id=key(f"{row.id}:{i}"),
                article=row.id,
                owner=data.get("research_owner"),
                content=data["title"] + "\n" + text[i : i + 1400],
            )
        )
