from defusedxml import ElementTree
from .base import digest


def parse(raw):
    root = ElementTree.fromstring(raw)
    if not root.tag.endswith("sdnList"):
        raise ValueError("Expected OFAC SDN XML")
    for entry in root.findall("{*}sdnEntry"):
        uid = entry.findtext("{*}uid")
        if not uid:
            raise ValueError("Missing entry ID")
        yield dict(
            id=digest("ofac", uid),
            source="ofac",
            kind=entry.findtext("{*}sdnType"),
            name=entry.findtext("{*}lastName"),
            programs=[p.text for p in entry.findall(".//{*}program")],
        )
