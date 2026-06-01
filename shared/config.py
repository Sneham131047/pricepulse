from pathlib import Path

PROJECT_NAME = "pricepulse"
ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
BRONZE_DIR = DATA_DIR / "bronze"
SILVER_DIR = DATA_DIR / "silver"
GOLD_DIR = DATA_DIR / "gold"
MODELS_DIR = DATA_DIR / "models"
METRICS_DIR = DATA_DIR / "metrics"

for path in (BRONZE_DIR, SILVER_DIR, GOLD_DIR, MODELS_DIR, METRICS_DIR):
    path.mkdir(parents=True, exist_ok=True)

MOCK_STORE_URL = "http://127.0.0.1:8001"
MOCK_API_URL = MOCK_STORE_URL
