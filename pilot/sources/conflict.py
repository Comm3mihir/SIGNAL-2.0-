import json
from .base import digest


def parse(raw, feed):
    if feed not in ("acled", "ucdp"):
        raise ValueError("Unsupported conflict format")
    acled = feed == "acled"
    for row in json.loads(raw)["data" if acled else "Result"]:
        source_id = row["event_id_cnty" if acled else "id"]
        if not source_id:
            raise ValueError("Missing source ID")
        yield dict(
            id=digest(feed, source_id),
            source=feed,
            country=row.get("country"),
            start=row.get("event_date" if acled else "date_start"),
            end=row.get("date_end"),
            precision=row.get("time_precision" if acled else "date_prec"),
            classification=row.get("event_type" if acled else "type_of_violence"),
        )
