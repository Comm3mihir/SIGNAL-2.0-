import json
from .datasets import sdmx, observation


def wto(raw):
    return sdmx(raw, "wto")


def comtrade(raw):
    for row in json.loads(raw)["data"]:
        series = ":".join(
            str(row[k])
            for k in (
                "flowCode",
                "partnerCode",
                "cmdCode",
                "customsCode",
                "motCode",
                "classificationCode",
            )
        )
        item = observation(
            "comtrade",
            series,
            str(row["period"]),
            row["primaryValue"],
            "USD",
            row["reporterISO"],
        )
        if item:
            yield item
