from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def write_bronze(df: pd.DataFrame, project: str, source: str) -> Path:
    from shared.config import BRONZE_DIR

    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
    out_dir = BRONZE_DIR / project / source
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{ts}.parquet"
    df.assign(_ingested_at=utc_now_iso()).to_parquet(path, index=False)
    return path


def write_silver(df: pd.DataFrame, project: str, table: str) -> Path:
    from shared.config import SILVER_DIR

    path = SILVER_DIR / project / f"{table}.parquet"
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(path, index=False)
    return path


def write_gold(df: pd.DataFrame, project: str, table: str) -> Path:
    from shared.config import GOLD_DIR

    path = GOLD_DIR / project / f"{table}.parquet"
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(path, index=False)
    return path


def read_latest_silver(project: str, table: str) -> pd.DataFrame:
    from shared.config import SILVER_DIR

    path = SILVER_DIR / project / f"{table}.parquet"
    if not path.exists():
        raise FileNotFoundError(f"Missing silver table: {path}")
    return pd.read_parquet(path)


def save_metrics(project: str, name: str, metrics: dict[str, Any]) -> Path:
    from shared.config import METRICS_DIR

    path = METRICS_DIR / project / f"{name}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {"recorded_at": utc_now_iso(), **metrics}
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return path
