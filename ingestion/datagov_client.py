"""Small client for the data.gov.in resource API.

Uses only the standard library so it runs before any dependencies are installed.
Endpoint shape: https://api.data.gov.in/resource/<resource_id>?api-key=...&format=json
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Iterator
from typing import Any

BASE_URL = "https://api.data.gov.in/resource"


class DataGovError(RuntimeError):
    pass


def build_url(
    resource_id: str,
    api_key: str,
    *,
    offset: int = 0,
    limit: int = 1000,
    filters: dict[str, str] | None = None,
) -> str:
    params: dict[str, str | int] = {
        "api-key": api_key,
        "format": "json",
        "offset": offset,
        "limit": limit,
    }
    for key, value in (filters or {}).items():
        params[f"filters[{key}]"] = value
    return f"{BASE_URL}/{resource_id}?{urllib.parse.urlencode(params)}"


def fetch_page(
    resource_id: str,
    api_key: str,
    *,
    offset: int = 0,
    limit: int = 1000,
    filters: dict[str, str] | None = None,
    retries: int = 3,
    timeout: int = 60,
) -> dict[str, Any]:
    """Fetch one page. Retries with backoff on network errors and 5xx/429."""
    url = build_url(resource_id, api_key, offset=offset, limit=limit, filters=filters)
    last_error: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            with urllib.request.urlopen(url, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            last_error = exc
            if exc.code not in (429, 500, 502, 503, 504):
                raise DataGovError(f"HTTP {exc.code} from data.gov.in: {exc.reason}") from exc
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            last_error = exc
        time.sleep(2**attempt)
    raise DataGovError(f"Failed after {retries} attempts: {last_error}")


def iter_records(
    resource_id: str,
    api_key: str,
    *,
    filters: dict[str, str] | None = None,
    page_size: int = 1000,
    max_pages: int | None = None,
) -> Iterator[dict[str, Any]]:
    """Yield every record, following offset paging until a short page comes back."""
    offset, pages = 0, 0
    while True:
        page = fetch_page(resource_id, api_key, offset=offset, limit=page_size, filters=filters)
        records = page.get("records") or []
        yield from records
        pages += 1
        if len(records) < page_size or (max_pages is not None and pages >= max_pages):
            return
        offset += page_size
