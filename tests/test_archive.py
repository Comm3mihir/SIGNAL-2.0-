from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from backend.observatory.archive import (
    Base,
    merge,
    Event,
    Observation,
    Document,
    Location,
    Source,
)


def fixture(i, url, place):
    return dict(
        id=str(i),
        url=url,
        location=place,
        category="Test",
        actors=["Fixture"],
        headline="Test",
        received="2026-01-01T00:00:00Z",
        indexed_at="2026-01-02T00:00:00Z",
        source="gdelt",
    )


def test_replay_and_locations():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        path = "/a-long-test-title-about-trade-and-energy"
        batch = {
            "items": [
                fixture(i, "https://example.org" + path + "?utm_source=" + str(i), p)
                for i, p in enumerate(["Nepal", "Israel", "Syria"] * 2)
            ]
            + [fixture(7, "https://example.net" + path, "Nepal")]
        }
        assert merge(db, batch) == 7 and merge(db, batch) == 0
        assert db.query(Document).count() == 2 and db.query(Observation).count() == 7
        event = db.query(Event).one().summary
        assert (
            len(event["mentions"]) == 3
            and event["flags"]
            and event["incident_location"] is None
        )
        assert db.query(Location).filter_by(role="coded mention").count() == 3
        assert (
            db.query(Source).filter_by(independence="possible syndication").count() == 1
        )
