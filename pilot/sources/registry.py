"""Only sources with validated payloads and approved rights are dispatchable."""

SOURCES = {
    "gdelt": (
        "https://data.gdeltproject.org/gdeltv2/lastupdate.txt",
        "global coded reports",
        "attribution required",
        None,
    ),
    "fed": (
        "https://www.federalreserve.gov/feeds/press_all.xml",
        "US official releases",
        "titles and links only",
        None,
    ),
    "rss": (None, "publisher feeds", "individual agreements", None),
    "fred": (
        "https://api.stlouisfed.org/fred/series/observations",
        "US economic series",
        "series-specific",
        "FRED_API_KEY",
    ),
    "world_bank": (
        "https://api.worldbank.org/v2",
        "global economic indicators",
        "series-specific",
        None,
    ),
    "imf": ("https://api.imf.org", "global economics", "review", None),
    "sanctions": (
        "https://sanctionslist.ofac.treas.gov/",
        "US sanctions",
        "review",
        None,
    ),
    "acled": (
        "https://acleddata.com",
        "global conflict",
        "authorization required",
        "ACLED_TOKEN",
    ),
    "ucdp": (
        "https://ucdpapi.pcr.uu.se",
        "conflict",
        "authorization required",
        "UCDP_TOKEN",
    ),
    "comtrade": (
        "https://comtradeapi.un.org",
        "global trade",
        "review",
        "COMTRADE_KEY",
    ),
    "wto": ("https://api.wto.org", "global trade", "review", "WTO_KEY"),
    "crossref": ("https://api.crossref.org/works", "research", "metadata terms", None),
    "arxiv": ("https://export.arxiv.org/api/query", "research", "review", None),
    "markets": (None, "delayed prices", "redistribution rights required", None),
}


def catalog():
    return [
        dict(
            id=k,
            endpoint=u,
            coverage=c,
            rights=r,
            requires_key=bool(a),
            status="scheduled" if k in ("gdelt", "fed") else "disabled",
            hours=6 if k in ("gdelt", "fed") else None,
        )
        for k, (u, c, r, a) in SOURCES.items()
    ]
