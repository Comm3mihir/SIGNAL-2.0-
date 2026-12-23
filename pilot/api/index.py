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
from fastapi import FastAPI, HTTPException, Response

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
BASE = "https://data.gdeltproject.org/gdeltv2/"
FED = "https://www.federalreserve.gov/feeds/press_all.xml"
RPC = "https://qfuqpusymlgjicpsmjcz.supabase.co/rest/v1/rpc/s2_overview"
CODES = {"04": "Consultation", "06": "Cooperation", "13": "Threat",
         "14": "Protest", "15": "Force posture", "16": "Relations",
         "17": "Coercion", "18": "Assault", "19": "Fighting"}


def digest(*parts):
    return hashlib.sha256(repr(parts).encode()).hexdigest()


def download(url):
    for attempt in range(2):
        try:
            with requests.get(url, timeout=(3, 6), stream=True, allow_redirects=False) as r:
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
            if attempt:
                raise
            time.sleep(1)


def link(url):
    u = urlsplit(url.strip())
    if u.scheme not in ('http', 'https') or not u.hostname or u.username or u.password:
        return None
    return urlunsplit((u.scheme, u.netloc.lower(), u.path, u.query, ''))


def fed(data):
    for item in ElementTree.fromstring(data).findall('./channel/item'):
        url = link(item.findtext('link', ''))
        title = item.findtext('title', '').strip()
        if not url or urlsplit(url).hostname != 'www.federalreserve.gov' or not title:
            continue
        date = item.findtext('pubDate')
        yield dict(id=digest(url, title), doc=digest('fed', url), url=url,
                   headline=title, category="Economy", location="United States",
                   published=parsedate_to_datetime(date).isoformat() if date else None,
                   actors=["Federal Reserve"])


def gdelt(data, stamp):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        if z.namelist() != [stamp + '.export.CSV'] or z.infolist()[0].file_size > 24000000:
            raise ValueError("Invalid archive")
        lines = z.read(z.namelist()[0]).decode().splitlines()
    for r in csv.reader(lines, delimiter='\t', quoting=csv.QUOTE_NONE):
        if len(r) != 61:
            raise ValueError("GDELT schema changed")
        category = CODES.get(r[28])
        url = link(r[60])
        if not category or not url or not r[52]:
            continue
        actors = [v for v in (r[6], r[16]) if v]
        title = category + " · " + r[52]
        if actors:
            title += " — " + " / ".join(actors)
        yield dict(doc=digest('gdelt', url), id=digest(url, r[1], r[26], r[52], actors),
                   headline=title, category=category, actors=actors, url=url, location=r[52],
                   lat=r[56] or None, lon=r[57] or None, code=r[26],
                   date=datetime.strptime(r[1], '%Y%m%d').date().isoformat(),
                   indexed=datetime.strptime(r[59], '%Y%m%d%H%M%S').replace(tzinfo=timezone.utc).isoformat())


@lru_cache(maxsize=4)
def collect(feed, window):
    if feed == 'fed':
        rows = fed(download(FED))
        cursor = str(window)
    else:
        manifest = download(BASE + 'lastupdate.txt').decode()
        size, checksum, path = manifest.splitlines()[0].split()
        cursor = path.rsplit('/', 1)[-1].split('.')[0]
        if not re.fullmatch(r'\d{14}', cursor):
            raise ValueError("Invalid manifest")
        data = download(BASE + cursor + '.export.CSV.zip')
        if len(data) != int(size) or hashlib.md5(data, usedforsecurity=False).hexdigest() != checksum:
            raise ValueError("Manifest mismatch")
        rows = gdelt(data, cursor)
    unique = {row['id']: row for row in rows}
    if not unique:
        raise ValueError("Empty sample")
    return dict(checkpoint=cursor, records=list(unique.values())[:40])


@app.get('/api/sample/{feed}')
def sample(feed: str, response: Response):
    if feed not in ('gdelt', 'fed'):
        raise HTTPException(404)
    response.headers['Cache-Control'] = 'public, s-maxage=900'
    try:
        return collect(feed, int(time.time() // 900))
    except Exception as exc:
        raise HTTPException(502, f'{feed} collection failed: {type(exc).__name__}') from exc


@app.get('/api/overview')
def overview(response: Response):
    result = requests.post(RPC, json={}, headers={'apikey': os.environ['SIGNAL_PUBLIC_KEY']}, timeout=8)
    result.raise_for_status()
    response.headers['Cache-Control'] = 'public, s-maxage=120'
    return result.json()


@app.get('/')
def health():
    return {'service': 'signal2', 'status': 'ok'}
