"""Streamlit dashboard for portfolio metrics and sample predictions."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
METRICS = ROOT / "data" / "metrics"


st.set_page_config(page_title="ML Scraping Portfolio", layout="wide")
st.title("ML + Scraping Portfolio Dashboard")

project = "pricepulse"
metrics_path = METRICS / project / "training.json"

if metrics_path.exists():
    st.subheader("Latest training metrics")
    st.json(json.loads(metrics_path.read_text(encoding="utf-8")))
else:
    st.warning(f"No metrics yet. Run: python -m {project}.run")

silver_path = ROOT / "data" / "silver" / project
if silver_path.exists():
    parquets = list(silver_path.glob("*.parquet"))
    if parquets:
        st.subheader("Silver data preview")
        df = pd.read_parquet(parquets[0])
        st.dataframe(df.head(25), use_container_width=True)
        st.caption(f"{len(df)} rows in {parquets[0].name}")
