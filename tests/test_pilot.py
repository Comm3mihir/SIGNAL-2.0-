"""Synthetic protocol fixtures. No network or database access."""
import io
import zipfile

import pytest
from pilot.api import index as pilot


def test_feed_replay_and_untrusted_links(monkeypatch):
    item = b'<item><title>Fixture</title><link>https://www.federalreserve.gov/example</link></item>'
    data = b'<rss><channel>' + item * 2 + item.replace(b'www.federalreserve.gov', b'example.org') + b'</channel></rss>'
    monkeypatch.setattr(pilot, 'download', lambda url: data)
    a = pilot.collect('fed', 1)['records']
    assert len(a) == 1 and a[0]['published'] is None
    assert a == pilot.collect('fed', 2)['records']
    assert pilot.link('javascript:alert(1)') is None


def archive(line):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w') as z:
        z.writestr('test.export.CSV', line)
    return buf.getvalue()


def test_coded_date_is_not_publication_time():
    row = [''] * 61
    row[1], row[26], row[28], row[52] = '20200101', '040', '04', 'Fixture'
    row[59], row[60] = '20200201100000', 'https://example.org/item#tracking'
    record, = pilot.gdelt(archive('\t'.join(row)), 'test')
    assert record['date'] == '2020-01-01' and 'published' not in record
    assert record['indexed'].startswith('2020-02-01')
    assert record['lat'] is None and record['url'] == 'https://example.org/item'


def test_reject_corrupt_input_and_retry(monkeypatch):
    with pytest.raises(ValueError):
        list(pilot.gdelt(archive('bad'), 'test'))
    calls = []
    def timeout(*args, **kwargs):
        calls.append(1)
        raise pilot.requests.Timeout()
    monkeypatch.setattr(pilot.requests, 'get', timeout)
    monkeypatch.setattr(pilot.time, 'sleep', lambda seconds: None)
    with pytest.raises(pilot.requests.Timeout):
        pilot.download(pilot.FED)
    assert len(calls) == 3


def test_tracking_parameters_do_not_split_documents():
    assert pilot.link("https://EXAMPLE.org/a?id=5&utm_source=wire#section") == "https://example.org/a?id=5"


def test_offline_formats_and_connector_hold():
    from pilot.sources import fred, world_bank, sanctions, conflict, registry
    import json
    data={'observations':[{'date':'2020','value':'.'},{'date':'2021','value':'4'}],'count':3,'offset':0}
    rows,page=fred.parse(json.dumps(data),'fixture','index')
    assert len(rows)==1 and page==2
    rows,page=world_bank.parse(json.dumps([{'page':1,'pages':1},[{'indicator':{'id':'test','value':'fixture'},'countryiso3code':'XXX','date':'2000','value':0}]]))
    assert page is None and rows[0]['value']==0
    assert list(sanctions.parse(b'<sdnList><sdnEntry><uid>1</uid></sdnEntry></sdnList>'))[0]['name'] is None
    assert list(conflict.parse('{"Result":[{"id":1}]}','ucdp'))[0]['start'] is None
    assert {s['id'] for s in registry.catalog() if s['status']=='scheduled'}=={'gdelt','fed'}
