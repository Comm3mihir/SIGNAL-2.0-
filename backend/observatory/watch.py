"""Session-scoped topic alerts for newly indexed reports."""

from sqlalchemy import Column, String, JSON, DateTime
from backend.models.database import Base
from backend.intelmap.models import now
import hashlib


class Watch(Base):
    __tablename__ = "watch_rules"
    id = Column(String(32), primary_key=True)
    owner = Column(String, index=True)
    term = Column(String)


class Alert(Base):
    __tablename__ = "watch_alerts"
    id = Column(String(32), primary_key=True)
    owner = Column(String, index=True)
    issued = Column(DateTime(timezone=True), default=now)
    data = Column(JSON)


def identify(value):
    return hashlib.sha256(value.encode()).hexdigest()[:32]


def match(db, row):
    import re

    text = " ".join(
        [row["title"], row["category"], *row["actors"], *row["mentions"]]
    ).casefold()
    for rule in db.query(Watch).yield_per(100):
        if re.search(r"(?<!\w)" + re.escape(rule.term) + r"(?!\w)", text):
            aid = identify(rule.id + row["id"])
            if not db.get(Alert, aid):
                db.add(
                    Alert(
                        id=aid,
                        owner=rule.owner,
                        data=dict(term=rule.term, title=row["title"], url=row["url"]),
                    )
                )
