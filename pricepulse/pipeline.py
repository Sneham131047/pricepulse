from __future__ import annotations

import numpy as np
import pandas as pd
from rapidfuzz import fuzz

from shared.quality import assert_max_null_rate, assert_non_empty, assert_price_sanity
from shared.storage import write_bronze, write_silver


def canonicalize_skus(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize SKU keys; fuzzy-dedupe near-duplicate titles within retailer."""
    out = df.copy()
    out["sku"] = out["sku"].astype(str).str.strip().str.upper()
    out["title_norm"] = out["title"].str.lower().str.strip()
    deduped = []
    for retailer, group in out.groupby("retailer"):
        seen: list[tuple[str, str]] = []
        keep_idx = []
        for idx, row in group.iterrows():
            duplicate = False
            for sku, title in seen:
                if fuzz.token_sort_ratio(row["title_norm"], title) > 92:
                    duplicate = True
                    break
            if not duplicate:
                seen.append((row["sku"], row["title_norm"]))
                keep_idx.append(idx)
        deduped.append(group.loc[keep_idx])
    return pd.concat(deduped, ignore_index=True)


def clean_prices(df: pd.DataFrame) -> pd.DataFrame:
    cleaned = df.copy()
    cleaned["price"] = pd.to_numeric(cleaned["price"], errors="coerce")
    cleaned = cleaned.dropna(subset=["price", "sku"])
    cleaned["scrape_ts"] = pd.to_datetime(cleaned.get("scrape_ts"), utc=True, errors="coerce")
    cleaned["in_stock"] = cleaned["in_stock"].astype(bool)
    return cleaned


def build_price_history(snapshots: list[pd.DataFrame]) -> pd.DataFrame:
    """Stack multiple scrape snapshots into time-series history."""
    hist = pd.concat(snapshots, ignore_index=True)
    hist = hist.sort_values(["retailer", "sku", "scrape_ts"])
    return hist


def engineer_features(history: pd.DataFrame) -> pd.DataFrame:
    """Lag and rolling features for forecasting."""
    df = history.copy()
    df = df.sort_values(["retailer", "sku", "scrape_ts"])
    g = df.groupby(["retailer", "sku"], group_keys=False)
    df["price_lag_1"] = g["price"].shift(1)
    df["price_lag_3"] = g["price"].shift(3)
    df["price_roll_mean_7"] = g["price"].transform(lambda s: s.rolling(7, min_periods=1).mean())
    df["price_volatility_7"] = g["price"].transform(lambda s: s.rolling(7, min_periods=2).std())
    df["rating_log"] = np.log1p(df["rating_count"].fillna(0))
    category_map = {c: i for i, c in enumerate(df["category"].astype(str).unique())}
    df["category_id"] = df["category"].map(category_map)
    next_price = g["price"].shift(-1)
    df["target_price_next"] = next_price
    df["target_undercut"] = (next_price < df["price"] * 0.97).astype(int)
    return df.dropna(subset=["price_lag_1", "target_price_next"])


def run_pipeline(raw: pd.DataFrame, project: str = "pricepulse") -> pd.DataFrame:
    write_bronze(raw, project, "store_api")
    cleaned = clean_prices(raw)
    silver = canonicalize_skus(cleaned)
    assert_non_empty(silver, "pricepulse_silver")
    assert_max_null_rate(silver, "price", max_rate=0.0)
    assert_price_sanity(silver)
    write_silver(silver, project, "catalog_snapshots")
    return silver
