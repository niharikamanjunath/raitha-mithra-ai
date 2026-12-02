"""Phase 0 probe: learn what the mandi price API actually returns.

Usage:
    python -m ingestion.probe_api              # first page only, saves a fixture
    python -m ingestion.probe_api --all        # every Karnataka record for today + market/commodity lists

Outputs:
    tests/fixtures/datagov_prices_sample.json  # real response, used by unit tests later
    data/probe/markets.csv                     # distinct markets (with --all)
    data/probe/commodities.csv                 # distinct commodities (with --all)
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

from config.settings import ROOT, load_settings
from ingestion.datagov_client import fetch_page, iter_records

FIXTURE = ROOT / "tests" / "fixtures" / "datagov_prices_sample.json"
PROBE_DIR = ROOT / "data" / "probe"

# data.gov.in has used both "state" and "state.keyword" as filter keys; try both.
STATE_FILTER_KEYS = ("state", "state.keyword")


def find_state_filter(resource_id: str, api_key: str, state: str) -> tuple[dict, dict[str, str]]:
    for key in STATE_FILTER_KEYS:
        filters = {key: state}
        page = fetch_page(resource_id, api_key, limit=10, filters=filters)
        if page.get("records"):
            return page, filters
    raise SystemExit(
        f"No records for state={state!r} with filter keys {STATE_FILTER_KEYS}. "
        "Check the state spelling and the resource id on the dataset's API tab."
    )


def describe(page: dict, filters: dict[str, str]) -> None:
    records = page.get("records") or []
    print(f"Filter used        : {filters}")
    print(f"Total (reported)   : {page.get('total')}")
    print(f"Records this page  : {len(records)}")
    fields = page.get("field") or []
    if fields:
        print("Fields (id: type) :")
        for f in fields:
            print(f"  - {f.get('id')}: {f.get('type')}")
    if records:
        print("Sample record      :")
        print(json.dumps(records[0], indent=2, ensure_ascii=False))


def write_counts(path: Path, header: str, counts: Counter) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow([header, "records"])
        for name, n in sorted(counts.items()):
            writer.writerow([name, n])


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--all", action="store_true", help="page through every record for the state")
    args = parser.parse_args()

    settings = load_settings()
    rid, key, state = settings.datagov_price_resource_id, settings.datagov_api_key, settings.scope.state

    page, filters = find_state_filter(rid, key, state)
    describe(page, filters)

    FIXTURE.parent.mkdir(parents=True, exist_ok=True)
    FIXTURE.write_text(json.dumps(page, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSaved fixture -> {FIXTURE.relative_to(ROOT)}")

    if not args.all:
        return

    markets: Counter = Counter()
    commodities: Counter = Counter()
    dates: Counter = Counter()
    total = 0
    for rec in iter_records(rid, key, filters=filters):
        total += 1
        markets[f"{rec.get('district')} | {rec.get('market')}"] += 1
        commodities[str(rec.get("commodity"))] += 1
        dates[str(rec.get("arrival_date"))] += 1

    write_counts(PROBE_DIR / "markets.csv", "district | market", markets)
    write_counts(PROBE_DIR / "commodities.csv", "commodity", commodities)
    print(f"\nRecords fetched    : {total}")
    print(f"Distinct markets   : {len(markets)}")
    print(f"Distinct commodities: {len(commodities)}")
    print(f"Arrival dates seen : {dict(dates)}")
    print(f"Wrote lists to {PROBE_DIR.relative_to(ROOT)}/ — use them to fill config/scope.yaml")

    wanted = set(settings.scope.commodities)
    missing = sorted(wanted - set(commodities))
    if missing:
        print(f"\nScope commodities not seen today (check spelling or season): {missing}")


if __name__ == "__main__":
    main()
