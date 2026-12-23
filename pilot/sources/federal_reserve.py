from .base import ElementTree, digest, link, parsedate_to_datetime, urlsplit


def fed(data):
    for item in ElementTree.fromstring(data).findall("./channel/item"):
        url = link(item.findtext("link", ""))
        title = item.findtext("title", "").strip()
        if not url or urlsplit(url).hostname != "www.federalreserve.gov" or not title:
            continue
        date = item.findtext("pubDate")
        yield dict(
            id=digest(url, title),
            doc=digest("fed", url),
            url=url,
            headline=title,
            category="Economy",
            location="United States",
            published=parsedate_to_datetime(date).isoformat() if date else None,
            actors=["Federal Reserve"],
        )
