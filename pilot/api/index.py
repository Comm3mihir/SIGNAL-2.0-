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
if __package__ == 'pilot.api':
    from pilot.sources.base import BASE, FED, RPC, download, link
    from pilot.sources.federal_reserve import fed
    from pilot.sources.gdelt import gdelt
else:
    from sources.base import BASE, FED, RPC, download, link
    from sources.federal_reserve import fed
    from sources.gdelt import gdelt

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
        import logging
        logging.error("source=%s status=failed reason=%s", feed, type(exc).__name__)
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
