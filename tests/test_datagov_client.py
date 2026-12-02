import io
import json
import urllib.parse

import pytest

from config.settings import load_scope
from ingestion import datagov_client
from ingestion.datagov_client import build_url, iter_records


def test_build_url_encodes_filters():
    url = build_url("abc-123", "KEY", offset=1000, limit=500, filters={"state": "Karnataka"})
    parsed = urllib.parse.urlparse(url)
    query = urllib.parse.parse_qs(parsed.query)
    assert parsed.path == "/resource/abc-123"
    assert query["api-key"] == ["KEY"]
    assert query["format"] == ["json"]
    assert query["offset"] == ["1000"]
    assert query["limit"] == ["500"]
    assert query["filters[state]"] == ["Karnataka"]


def test_iter_records_follows_paging(monkeypatch):
    pages = {0: [{"id": i} for i in range(3)], 3: [{"id": 3}]}
    seen_offsets = []

    def fake_fetch_page(resource_id, api_key, *, offset, limit, filters):
        seen_offsets.append(offset)
        return {"records": pages.get(offset, [])}

    monkeypatch.setattr(datagov_client, "fetch_page", fake_fetch_page)
    records = list(iter_records("rid", "key", page_size=3))
    assert [r["id"] for r in records] == [0, 1, 2, 3]
    assert seen_offsets == [0, 3]


def test_fetch_page_raises_on_client_error(monkeypatch):
    import urllib.error

    def fake_urlopen(url, timeout):
        raise urllib.error.HTTPError(url, 403, "Forbidden", hdrs=None, fp=io.BytesIO(b""))

    monkeypatch.setattr(datagov_client.urllib.request, "urlopen", fake_urlopen)
    with pytest.raises(datagov_client.DataGovError, match="HTTP 403"):
        datagov_client.fetch_page("rid", "key", retries=1)


def test_fetch_page_parses_json(monkeypatch):
    class FakeResp(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

    body = json.dumps({"total": 1, "records": [{"market": "Kolar"}]}).encode()
    monkeypatch.setattr(datagov_client.urllib.request, "urlopen", lambda url, timeout: FakeResp(body))
    page = datagov_client.fetch_page("rid", "key")
    assert page["records"][0]["market"] == "Kolar"


def test_scope_file_is_valid():
    scope = load_scope()
    assert scope.state == "Karnataka"
    assert len(scope.commodities) == 10
