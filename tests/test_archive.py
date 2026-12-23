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


def test_destination():
    from sqlalchemy.engine import make_url
    from backend.models.isolation import analysis_connection

    url = make_url(
        "postgresql://s2_runtime@db.qfuqpusymlgjicpsmjcz.supabase.co/postgres?sslmode=verify-full"
    )
    assert analysis_connection(url)
    for other in [
        url.set(host="example.org"),
        url.set(username="postgres"),
        url.set(query={}),
        url.update_query_dict({"hostaddr": "127.0.0.1"}),
    ]:
        assert not analysis_connection(other)


def test_watch_and_exclusion():
    from backend.observatory.watch import Watch, Alert

    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        db.add(Watch(id="test", owner="one", term="trade"))
        db.commit()
        batch = {
            "items": [
                fixture(
                    1,
                    "https://example.org/trade-agreement-signing-in-country",
                    "Example",
                ),
                fixture(
                    2,
                    "https://example.org/celebrity-trade-story-about-gossip",
                    "Example",
                ),
            ]
        }
        merge(db, batch)
        merge(db, batch)
        assert db.query(Alert).one().owner == "one"
        assert db.query(Observation).count() == 2


def test_missing_provider_and_feature_flags(monkeypatch):
    from backend.observatory import gate

    monkeypatch.setenv("SIGNAL_FEATURES", "assistant,intelmap,overview")
    monkeypatch.setattr(gate, "providers", lambda task: [])
    assert gate.features() == ["overview"]


def test_source_failure_does_not_hide_other_sources():
    from backend.observatory.service import import_snapshot, archive

    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        broken = fixture(1, "https://example.org/a", "Nepal")
        broken["received"] = "bad date"
        other = fixture(2, "https://example.org/b", "United States")
        other.update(source="fed", published="2020-01-01T00:00:00Z")
        assert import_snapshot(db, {"items": [broken, other]}) == 1
        data = archive("US", None, None, False, db)
        assert data["items"][0]["published_at"].startswith("2020")
        assert any(s.get("error") for s in data["sources"] if s["id"] == "gdelt")
        assert archive("NP", None, None, False, db)["items"] == []
