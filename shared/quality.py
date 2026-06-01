from __future__ import annotations

import pandas as pd


class DataQualityError(Exception):
    pass


def assert_non_empty(df: pd.DataFrame, name: str) -> None:
    if df.empty:
        raise DataQualityError(f"{name}: dataframe is empty")


def assert_max_null_rate(df: pd.DataFrame, column: str, max_rate: float) -> None:
    if column not in df.columns:
        raise DataQualityError(f"Missing column: {column}")
    rate = float(df[column].isna().mean())
    if rate > max_rate:
        raise DataQualityError(f"{column}: null rate {rate:.2%} exceeds {max_rate:.2%}")


def assert_price_sanity(df: pd.DataFrame, price_col: str = "price", max_jump: float = 0.5) -> None:
    if price_col not in df.columns or len(df) < 2:
        return
    sorted_df = df.sort_values("scrape_ts") if "scrape_ts" in df.columns else df
    pct_change = sorted_df[price_col].pct_change().abs()
    if (pct_change > max_jump).any():
        bad = int((pct_change > max_jump).sum())
        raise DataQualityError(f"{price_col}: {bad} rows exceed {max_jump:.0%} step change")
