import json
from .datasets import observation


def parse(raw, series, units):
    batch = json.loads(raw)
    rows = [
        observation("fred", series, r["date"], r["value"], units)
        for r in batch["observations"]
    ]
    offset = int(batch["offset"]) + len(rows)
    return [r for r in rows if r], offset if rows and offset < int(
        batch["count"]
    ) else None
