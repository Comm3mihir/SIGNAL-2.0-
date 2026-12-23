"""Keep private blobs out of job metadata and remove them after parsing."""

from pathlib import PurePath
from hashlib import sha256
from fastapi import HTTPException
from sqlalchemy import Column, String, LargeBinary
from backend.models.database import Base
from backend.intelmap.models import Job, Article
from backend.research.documents import extract


class Upload(Base):
    __tablename__ = "pending_research"
    id = Column(String(64), primary_key=True)
    filename = Column(String)
    body = Column(LargeBinary)


def enqueue(db, owner, filename, body):
    if (
        not body
        or len(body) > 5000000
        or PurePath(filename).suffix.lower()
        not in {".pdf", ".docx", ".xlsx", ".csv", ".txt"}
    ):
        raise HTTPException(422, "Use a supported nonempty document up to 5 MB.")
    jid = sha256(owner.encode() + filename.encode() + b"\0" + body).hexdigest()
    previous = db.get(Job, jid)
    if previous:
        source = db.get(Article, jid[:32])
        if source and source.data.get("removed"):
            raise HTTPException(
                409,
                "This upload was removed. Rename the file before importing it again.",
            )
        return {"job": jid}
    if db.query(Upload).count() >= 10:
        raise HTTPException(429, "Processing capacity reached. Retry later.")
    db.add(Upload(id=jid, filename=filename, body=body))
    db.add(Job(id=jid, kind="extract", priority=5, payload={"research_owner": owner}))
    db.commit()
    return {"job": jid}


def process(db, item):
    from backend.api.research import save

    blob = db.get(Upload, item.id)
    if not blob:
        raise ValueError("Upload missing")
    try:
        text = extract(blob.filename, blob.body)
        save(
            db,
            item.payload["research_owner"],
            blob.filename,
            text,
            PurePath(blob.filename).suffix[1:].upper(),
            blob.filename,
            identifier=item.id[:32],
            commit=False,
        )
    except (ValueError, HTTPException, UnicodeError):
        db.delete(blob)
        return "Check file format, session capacity and encryption. Scanned documents require OCR."
    db.delete(blob)
    return None
