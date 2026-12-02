"""Load settings from the environment (.env) and the scope file."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SCOPE_FILE = ROOT / "config" / "scope.yaml"


def _load_dotenv(path: Path = ROOT / ".env") -> None:
    """Minimal .env loader so Phase 0 needs no extra dependency.

    Values already set in the real environment win over the file.
    """
    if not path.exists():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


@dataclass(frozen=True)
class Scope:
    state: str
    commodities: list[str]
    markets: list[str] = field(default_factory=list)
    languages: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class Settings:
    datagov_api_key: str
    datagov_price_resource_id: str
    scope: Scope


def load_scope(path: Path = SCOPE_FILE) -> Scope:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return Scope(
        state=data["state"],
        commodities=list(data.get("commodities") or []),
        markets=list(data.get("markets") or []),
        languages=list(data.get("languages") or []),
    )


def load_settings() -> Settings:
    _load_dotenv()
    api_key = os.environ.get("DATAGOV_API_KEY", "")
    if not api_key:
        raise RuntimeError("DATAGOV_API_KEY is not set. Copy .env.example to .env and add your key.")
    return Settings(
        datagov_api_key=api_key,
        datagov_price_resource_id=os.environ.get(
            "DATAGOV_PRICE_RESOURCE_ID", "9ef84268-d588-465a-a308-a864a43d0070"
        ),
        scope=load_scope(),
    )
