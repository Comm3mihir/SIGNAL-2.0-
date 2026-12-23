from .base import CODES, digest, link, csv, io, zipfile, datetime, timezone


def gdelt(data, stamp):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        if (
            z.namelist() != [stamp + ".export.CSV"]
            or z.infolist()[0].file_size > 24000000
        ):
            raise ValueError("Invalid archive")
        lines = z.read(z.namelist()[0]).decode().splitlines()
    for r in csv.reader(lines, delimiter="\t", quoting=csv.QUOTE_NONE):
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
        yield dict(
            doc=digest("gdelt", url),
            id=digest(url, r[1], r[26], r[52], actors),
            headline=title,
            category=category,
            actors=actors,
            url=url,
            location=r[52],
            lat=r[56] or None,
            lon=r[57] or None,
            code=r[26],
            date=datetime.strptime(r[1], "%Y%m%d").date().isoformat(),
            indexed=datetime.strptime(r[59], "%Y%m%d%H%M%S")
            .replace(tzinfo=timezone.utc)
            .isoformat(),
        )
