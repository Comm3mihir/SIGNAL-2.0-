"""Conservative candidate clusters. Coded locations are never verified incident points."""

import re
from datetime import date, datetime, timezone
from hashlib import sha256
from urllib.parse import unquote, urlsplit

from sqlalchemy import Column, String, JSON, ForeignKey, Text, DateTime
from backend.models.database import Base
from backend.observatory import watch
from backend.intelmap.models import Article, now
from backend.intelmap.jobs import queue_matches
from pilot.sources.base import link


class Document(Base):
    __tablename__ = "documents"
    id = Column(String(32), primary_key=True)
    canonical = Column(Text, unique=True)
    digest = Column(String(64), index=True)
    metadata_fields = Column(JSON)


class Event(Base):
    __tablename__ = "events"
    id = Column(String(32), primary_key=True)
    updated_at = Column(DateTime(timezone=True), index=True)
    summary = Column(JSON)


class Observation(Base):
    __tablename__ = "event_observations"
    id = Column(String(64), primary_key=True)
    document = Column(ForeignKey("documents.id"), index=True)
    event = Column(ForeignKey("events.id"), index=True)
    payload = Column(JSON)


class Source(Base):
    __tablename__ = "event_sources"
    event = Column(ForeignKey("events.id"), primary_key=True)
    document = Column(ForeignKey("documents.id"), primary_key=True)
    independence = Column(String)


class Entity(Base):
    __tablename__ = "entities"
    name = Column(String, primary_key=True)


class Actor(Base):
    __tablename__ = "event_entities"
    event = Column(ForeignKey("events.id"), primary_key=True)
    name = Column(ForeignKey("entities.name"), primary_key=True)


class Location(Base):
    __tablename__ = "event_locations"
    event = Column(ForeignKey("events.id"), primary_key=True)
    name = Column(String, primary_key=True)
    role = Column(String, default="coded mention")


class Registry(Base):
    __tablename__ = "source_registry"
    id = Column(String, primary_key=True)
    health = Column(JSON)


class Run(Base):
    __tablename__ = "ingestion_runs"
    id = Column(String, primary_key=True)
    payload = Column(JSON)


def key(s):
    return sha256(s.encode()).hexdigest()[:32]


def words(text):
    return set(re.findall(r"\w{3,}", text.casefold())) - {
        "the",
        "and",
        "for",
        "with",
        "from",
        "html",
        "com",
    }


def stamp(s):
    if not s:
        return None
    dt = datetime.fromisoformat(s)
    if dt.tzinfo is None:
        raise ValueError("timestamp lacks timezone")
    return dt.astimezone(timezone.utc)


def normalize(r):
    url = link(r["url"])
    if not url or r["source"] not in ("fed", "gdelt"):
        raise ValueError("invalid source")
    received = stamp(r["received"])
    if not received:
        raise ValueError("missing collection date")
    flags = []
    for field in ("published", "indexed_at"):
        t = stamp(r.get(field))
        if t and t > received:
            flags.append(field + " after collection")
    if r.get("occurred_on") and date.fromisoformat(r["occurred_on"]) > received.date():
        flags.append("coded date after collection")
    fed = r["source"] == "fed"
    slug = unquote(urlsplit(url).path).rstrip("/").split("/")[-1].replace("-", " ")
    title = r["headline"] if fed else slug
    tokens = words(title)
    reject = bool(
        tokens
        & {
            "celebrity",
            "celebrities",
            "mansion",
            "redcarpet",
            "gossip",
            "showbiz",
            "kardashian",
            "bollywood",
        }
        or re.search(
            "property for sale|luxury home|best practices|real estate listings",
            title,
            re.I,
        )
    )
    return dict(
        id=key(url),
        url=url,
        title=title if len(tokens) >= 4 else r["headline"],
        publisher=urlsplit(url).hostname,
        category=r["category"],
        source=r["source"],
        published_at=r.get("published"),
        occurred_at=None,
        coded_date=r.get("occurred_on"),
        indexed_at=r.get("indexed_at"),
        collected_at=r["received"],
        flags=flags,
        status="Official release" if fed else "Reported claim",
        relevance="review" if reject else "candidate",
        actors=sorted(set(r.get("actors") or [])),
        mentions=[r["location"]] if r.get("location") else [],
        incident_location=None,
        actor_nationality=None,
        publisher_location=None,
        content_hash=sha256(" ".join(title.casefold().split()).encode()).hexdigest()
        if len(tokens) >= 4
        else None,
    )


def similar(a, b):
    if not a["content_hash"] or not b["content_hash"]:
        return False
    x, y = words(a["title"]), words(b["title"])
    return a["content_hash"] == b["content_hash"] or (
        len(x & y) >= 6
        and len(x & y) / len(x | y) >= 0.8
        and a["coded_date"]
        and a["coded_date"] == b["coded_date"]
        and set(a["actors"]).intersection(b["actors"])
        and set(a["mentions"]).intersection(b["mentions"])
    )


from backend.observatory.search import index_article


def merge(db, batch):
    if db.bind.dialect.name == "postgresql":
        from sqlalchemy import text
        db.execute(text("SELECT pg_advisory_xact_lock(21865732)"))
    count = 0
    for run in batch.get("runs") or []:
        db.merge(Registry(id=run["source"], health=run))
        db.merge(Run(id=key(run["source"] + run["received"]), payload=run))
    for r in batch.get("items") or []:
        d = normalize(r)
        oid = key(r["id"] + d["id"])
        if db.get(Observation, oid):
            continue
        doc = db.get(Document, d["id"])
        if doc is None:
            doc = Document(
                id=d["id"],
                canonical=d["url"],
                digest=d["content_hash"],
                metadata_fields=d,
            )
            db.add(doc)
            db.flush()
        previous = db.query(Source).filter_by(document=d["id"]).first()
        cluster = (
            db.get(Event, previous.event)
            if previous
            else next(
                (
                    e
                    for e in db.query(Event)
                    .order_by(Event.updated_at.desc())
                    .limit(500)
                    if similar(d, e.summary)
                ),
                None,
            )
        )
        if not cluster:
            cluster = Event(id=d["id"], summary=d, updated_at=now())
            db.add(cluster)
            db.flush()
        if not previous:
            db.add(
                Source(
                    event=cluster.id,
                    document=d["id"],
                    independence="unknown"
                    if cluster.id == d["id"]
                    else "possible syndication",
                )
            )
        data = dict(cluster.summary)
        for k in ("mentions", "actors", "flags"):
            data[k] = sorted(set(data[k] + d[k]))
        cluster.summary = data
        cluster.updated_at = now()
        for name in d["actors"]:
            db.merge(Entity(name=name))
            db.flush()
            db.merge(Actor(event=cluster.id, name=name))
        for name in d["mentions"]:
            db.merge(
                Location(
                    event=cluster.id,
                    name=name,
                    role="issuer jurisdiction"
                    if d["source"] == "fed"
                    else "coded mention",
                )
            )
        db.add(Observation(id=oid, event=cluster.id, document=d["id"], payload=r))
        db.flush()
        if (
            d["relevance"] == "candidate"
            and cluster.id == d["id"]
            and not db.get(Article, d["id"])
        ):
            instant = stamp(d["published_at"] or d["collected_at"])
            article = Article(
                id=d["id"],
                fingerprint=d["content_hash"] or d["id"],
                published_at=instant,
                data={
                    **d,
                    "published_at": instant.isoformat(),
                    "date_is_retrieval_time": not d["published_at"],
                    "provenance": "collector",
                    "regions": [],
                    "topics": [d["category"]],
                    "excerpt": r["headline"]
                    + " · "
                    + d["status"]
                    + " · locations unverified",
                },
            )
            db.add(article)
            db.flush()
            index_article(db, article)
            queue_matches(db, article)
            from backend.observatory.watch import match

            match(db, d)
        count += 1
    db.commit()
    return count
