from .base import digest
from .rss import parse


def fed(data):
    for item in parse(data, {"www.federalreserve.gov"}):
        yield dict(
            **item,
            doc=digest("fed", item["url"]),
            category="Economy",
            location="United States",
            actors=["Federal Reserve"],
        )
