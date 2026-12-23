from defusedxml import ElementTree
from email.utils import parsedate_to_datetime
from .base import digest, link
from urllib.parse import urlsplit


def parse(raw, hosts):
    for item in ElementTree.fromstring(raw).findall("./channel/item"):
        url = link(item.findtext("link", ""))
        title = item.findtext("title", "").strip()
        if not url or urlsplit(url).hostname not in hosts or not title:
            continue
        date = item.findtext("pubDate")
        yield dict(
            id=digest(url, title),
            url=url,
            headline=title,
            published=parsedate_to_datetime(date).isoformat() if date else None,
        )
