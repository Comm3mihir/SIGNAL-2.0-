import csv
import hashlib
import io
import os
import re
import zipfile
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from functools import lru_cache
from urllib.parse import urlsplit, urlunsplit
import time

import requests
from defusedxml import ElementTree


BASE = "https://data.gdeltproject.org/gdeltv2/"
FED = "https://www.federalreserve.gov/feeds/press_all.xml"
RPC = "https://qfuqpusymlgjicpsmjcz.supabase.co/rest/v1/rpc/s2_overview"
CODES = {
    "04": "Consultation",
    "06": "Cooperation",
    "13": "Threat",
    "14": "Protest",
    "15": "Force posture",
    "16": "Relations",
    "17": "Coercion",
    "18": "Assault",
    "19": "Fighting",
}


def digest(*parts):
    return hashlib.sha256(repr(parts).encode()).hexdigest()


def download(url):
    for attempt in range(3):
        try:
            with requests.get(
                url, timeout=(3, 6), stream=True, allow_redirects=False
            ) as r:
                r.raise_for_status()
                if r.status_code != 200:
                    raise ValueError("Unexpected redirect")
                buf = bytearray()
                for chunk in r.iter_content(65536):
                    buf.extend(chunk)
                    if len(buf) > 4_000_000:
                        raise ValueError("Source exceeds size limit")
                return bytes(buf)
        except (requests.Timeout, requests.ConnectionError):
            if attempt == 2:
                raise
            time.sleep(2**attempt)


def link(url):
    u = urlsplit(url.strip())
    if u.scheme not in ("http", "https") or not u.hostname or u.username or u.password:
        return None
    from urllib.parse import parse_qsl, urlencode

    query = urlencode(
        [
            (k, v)
            for k, v in parse_qsl(u.query, keep_blank_values=True)
            if not k.lower().startswith(("utm_", "fbclid", "gclid"))
        ]
    )
    return urlunsplit((u.scheme, u.netloc.lower(), u.path, query, ""))
