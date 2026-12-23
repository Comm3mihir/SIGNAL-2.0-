"""Read-only public discovery and scheduled, fixed-origin collection bridge."""

import os
from datetime import date
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy import func
from backend.models.database import get_db
from backend.observatory.archive import Event, Registry, Source, merge
from backend.observatory.gate import features
from backend.research.countries import COUNTRIES
from backend.research.world_intelligence import read_record
from backend.research.market_ticker import ticker_view
from pilot.sources.registry import catalog

router = APIRouter(prefix="/api/workspace")


def synchronize(db):
    import requests

    origin = os.environ.get("SIGNAL_COLLECTOR_URL", "").rstrip("/")
    if origin != "https://signal-2-collector.vercel.app":
        raise ValueError("Unapproved collector")
    response = requests.get(origin + "/api/overview", timeout=15, allow_redirects=False)
    if response.status_code != 200:
        raise RuntimeError("Collector unavailable")
    return import_snapshot(db, response.json())


def import_snapshot(db, batch):
    import logging
    from backend.intelmap.models import now

    total = 0
    if (
        not isinstance(batch, dict)
        or not isinstance(batch.get("items") or [], list)
        or len(batch.get("items") or []) > 240
    ):
        raise ValueError("Invalid collector envelope")
    for name in ("gdelt", "fed"):
        runs = [r for r in batch.get("runs") or [] if r.get("source") == name]
        rows = [r for r in batch.get("items") or [] if r.get("source") == name]
        try:
            total += merge(db, {"runs": runs, "items": rows})
        except (KeyError, TypeError, ValueError) as exc:
            db.rollback()
            previous = db.get(Registry, name)
            health = dict(previous.health if previous else {})
            health.update(
                source=name,
                error="Invalid collector record. Inspect source schema.",
                received=now().isoformat(),
            )
            merge(db, {"runs": [health], "items": []})
            logging.warning(
                "feed=%s state=invalid exception=%s", name, type(exc).__name__
            )
    return total


@router.get("/capabilities")
def capabilities(db=Depends(get_db)):
    db.query(Event.id).limit(1).all()
    return {"version": 1, "features": features()}


@router.get("/archive")
def archive(
    country: str = Query("", max_length=2),
    since: date | None = None,
    until: date | None = None,
    review: bool = False,
    db=Depends(get_db),
):
    if country and country not in COUNTRIES:
        raise HTTPException(404, "Unknown country")
    sources = {r.id: r.health for r in db.query(Registry)}
    counts = dict(db.query(Source.event, func.count()).group_by(Source.event).all())
    items = []
    for event in db.query(Event).order_by(Event.updated_at.desc()).limit(500):
        row = event.summary
        if (row["relevance"] == "review") != review:
            continue
        geography = {s.split(",")[-1].strip().casefold() for s in row["mentions"]}
        codes = [c for c, v in COUNTRIES.items() if v["name"].casefold() in geography]
        if country and country not in codes:
            continue
        day = (row.get("published_at") or row.get("coded_date") or "")[:10]
        if (since or until) and (
            not day or since and day < str(since) or until and day > str(until)
        ):
            continue
        items.append(
            {
                **row,
                "countries": codes,
                "documents": counts.get(event.id, 0),
                "updated_at": event.updated_at,
            }
        )
    return {
        "items": sorted(
            items,
            key=lambda i: i["published_at"] or i["coded_date"] or "",
            reverse=True,
        ),
        "countries": {
            c: {k: v[k] for k in ("name", "location", "region")}
            for c, v in COUNTRIES.items()
        },
        "sources": [{**s, **sources.get(s["id"], {})} for s in catalog()],
    }


@router.get("/markets")
def markets(db=Depends(get_db)):
    return ticker_view(read_record(db, "snapshot", {}))


from backend.observatory.statistics import Study, analyze
from backend.intelmap.access import throttle
from fastapi import Request


@router.post("/study")
def study(body: Study, request: Request, db=Depends(get_db)):
    throttle(db, "study", 120, request=request, per_client=20)
    return analyze(body)
