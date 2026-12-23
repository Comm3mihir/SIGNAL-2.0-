"""Offline import contracts. Network dispatch is restricted to approved sources."""

import json
import math
from .base import digest


def observation(feed, series, period, value, units, region=None):
    if value is None or value in ("", "."):
        return None
    number = float(value)
    if not math.isfinite(number) or not period or not series:
        raise ValueError("Invalid observation")
    return dict(
        id=digest(feed, series, region, period),
        source=feed,
        series=series,
        period=period,
        value=number,
        units=units,
        region=region,
    )


def sdmx(raw, feed):
    # SDMX-JSON 1.0 with time observations and explicit dimension metadata.
    payload = json.loads(raw)
    dims = payload["structure"]["dimensions"]
    times = dims["observation"]
    if len(times) != 1 or times[0]["id"] != "TIME_PERIOD":
        raise ValueError("Time dimension required")
    for dataset in payload["dataSets"]:
        for key, series in dataset["series"].items():
            tags = {
                dim["id"]: dim["values"][int(i)]["id"]
                for dim, i in zip(dims["series"], key.split(":"), strict=True)
            }
            for index, values in series["observations"].items():
                row = observation(
                    feed,
                    json.dumps(tags, sort_keys=True),
                    times[0]["values"][int(index)]["id"],
                    values[0],
                    tags.get("UNIT_MEASURE"),
                    tags.get("REF_AREA"),
                )
                if row:
                    yield row
