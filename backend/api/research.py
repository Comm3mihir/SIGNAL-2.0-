import hashlib
import re

from fastapi import APIRouter, Body, Depends, HTTPException, Query, Request
from pydantic import Field, HttpUrl
from sqlalchemy.orm import Session

from backend.intelmap.access import throttle
from backend.intelmap.article_fetch import ArticleUnavailable, retrieve
from backend.intelmap.contracts import StrictModel
from backend.intelmap.models import Article, now, uid
from backend.models.database import get_db
from backend.research.documents import extract
from backend.observatory.uploads import enqueue

router = APIRouter(prefix="/api/research", tags=["Private research"])


def session_owner(request, required=False):
    token = request.headers.get("x-research-session", "")
    if re.fullmatch(r"[a-f0-9]{64}", token):
        return hashlib.sha256(token.encode()).hexdigest()
    if required:
        raise HTTPException(400, "A browser research session is required.")
    return None


def visible_owner(record_owner, owner):
    return record_owner is None or record_owner == owner


def research_rows(db, owner):
    return db.query(Article).filter(Article.data["research_owner"].as_string() == owner,
                                    Article.data["removed"].as_boolean().is_(None),
                                    Article.data["provenance"].as_string() == "research")


def public_source(row):
    return {key: value for key, value in row.data.items() if key != "research_owner"}


class SourceInput(StrictModel):
    title: str = Field(default="", max_length=180)
    text: str = Field(default="", max_length=15000)
    url: HttpUrl | None = None


def save(db, owner, title, content, kind, original, url="", identifier=None, commit=True):
    if research_rows(db, owner).count() >= 20:
        raise HTTPException(409, "Remove a source before adding another. Each session can hold 20 sources.")
    instant = now()
    identifier = identifier or uid()
    data = {"id": identifier, "title": title[:180], "publisher": "Private research", "url": url,
            "excerpt": content[:650], "content": content, "published_at": instant.isoformat(),
            "regions": [], "topics": [], "provenance": "research", "date_is_retrieval_time": True,
            "research_owner": owner, "kind": kind, "original": original, "status": "ready",
            "metadata": {"characters": len(content)}}
    row = Article(id=identifier, data=data, published_at=instant,
                  fingerprint=hashlib.sha256(content.encode()).hexdigest())
    db.add(row)
    db.flush()
    from backend.observatory.search import index_article
    index_article(db, row)
    if commit:
        db.commit()
    return public_source(row)


@router.get("/sources")
def list_sources(request: Request, db: Session = Depends(get_db)):
    return [public_source(row) for row in research_rows(db, session_owner(request, True))
            .order_by(Article.published_at.desc()).limit(20)]


@router.post("/sources", status_code=201)
def ingest(req: SourceInput, request: Request, db: Session = Depends(get_db)):
    owner = session_owner(request, True)
    throttle(db, "research", 50, request=request, per_client=12)
    if req.url:
        try:
            article = retrieve(str(req.url))
        except ArticleUnavailable as error:
            raise HTTPException(422, str(error)) from error
        return save(db, owner, article["title"], article["content"], "Website", str(req.url), article["url"])
    if not req.title or not req.text:
        raise HTTPException(422, "Enter a title and some source text.")
    return save(db, owner, req.title, req.text, "Text", req.title)


@router.post("/upload", status_code=201)
def upload(request: Request, filename: str = Query(min_length=1, max_length=200),
           body: bytes = Body(media_type="application/octet-stream"), db: Session = Depends(get_db)):
    owner = session_owner(request, True)
    throttle(db, "research", 50, request=request, per_client=12)
    try:
        content = extract(filename, body)
    except ValueError as error:
        raise HTTPException(422, str(error)) from error
    except Exception as error:
        raise HTTPException(422, "The document could not be read. Check that the file is valid and unencrypted.") from error
    return save(db, owner, filename, content, filename.rsplit(".", 1)[-1].upper(), filename)


@router.delete("/sources/{source_id}", status_code=204)
def remove(source_id: str, request: Request, db: Session = Depends(get_db)):
    row = research_rows(db, session_owner(request, True)).filter(Article.id == source_id).first()
    if not row:
        raise HTTPException(404, "Research source unavailable.")
    from backend.observatory.search import Chunk
    db.query(Chunk).filter_by(article=row.id).delete()
    row.data = {**row.data, "removed": True, "content": "", "excerpt": ""}
    db.commit()


@router.post("/search")
def search(request: Request, q: str = Body(min_length=3,max_length=300),
           entity: str = Body("",max_length=80), db: Session = Depends(get_db)):
    from backend.observatory.search import retrieve
    throttle(db, "search", 120, request=request, per_client=30)
    return retrieve(db, q, session_owner(request), entity=entity)

from backend.observatory.watch import Watch, Alert, identify

@router.get("/watch")
def alerts(request: Request, db: Session = Depends(get_db)):
    owner=session_owner(request,True)
    return {"terms":[r.term for r in db.query(Watch).filter_by(owner=owner)],
        "alerts":[a.data for a in db.query(Alert).filter_by(owner=owner).order_by(Alert.issued.desc()).limit(30)]}

@router.put("/watch")
def configure(request: Request, terms:list[str]=Body(max_length=15), db: Session = Depends(get_db)):
    owner=session_owner(request,True)
    throttle(db,"watch",60,request=request,per_client=10)
    if any(not 2<=len(t.strip())<=80 for t in terms): raise HTTPException(422,"Use 2 to 80 characters per term")
    db.query(Watch).filter_by(owner=owner).delete()
    for t in set(t.strip().casefold() for t in terms):
        db.add(Watch(id=identify(owner+t),owner=owner,term=t))
    db.commit()
    return alerts(request,db)

@router.post('/queue',status_code=202)
def queue(request:Request,filename:str=Query(min_length=1,max_length=200),
          body:bytes=Body(media_type="application/octet-stream"),db:Session=Depends(get_db)):
    owner=session_owner(request,True)
    throttle(db,'research',50,request=request,per_client=12)
    return enqueue(db,owner,filename,body)

@router.get('/queue/{job_id}')
def progress(job_id:str,request:Request,db:Session=Depends(get_db)):
    from backend.intelmap.models import Job
    owner=session_owner(request,True)
    job=db.get(Job,job_id)
    if not job or job.kind!='extract' or job.payload.get('research_owner')!=owner:
        raise HTTPException(404,'Job unavailable.')
    row=research_rows(db,owner).filter_by(id=job_id[:32]).first() if job.state=='complete' else None
    return {'state':job.state,'error':job.error,'source':public_source(row) if row else None}
