import json
from .datasets import observation


def parse(raw):
    metadata, rows = json.loads(raw)
    values = []
    for r in rows:
        item = observation(
            "world_bank",
            r["indicator"]["id"],
            r["date"],
            r["value"],
            r.get("unit"),
            r["countryiso3code"],
        )
        if item:
            values.append(
                {
                    **item,
                    "label": r["indicator"]["value"],
                    "dataset_updated": metadata.get("lastupdated"),
                }
            )
    page = int(metadata["page"])
    return values, page + 1 if page < int(metadata["pages"]) else None
