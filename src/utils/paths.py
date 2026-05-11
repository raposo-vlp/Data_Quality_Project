from pathlib import Path

# raiz do projeto (DataQualityProject)
BASE_DIR = Path(__file__).resolve().parents[2]

DATA_DIR = BASE_DIR / "data"

RAW_DIR = DATA_DIR / "raw"
TRUSTED_DIR = DATA_DIR / "trusted"
VALIDATION_DIR = DATA_DIR / "validation_results"

PRICES_DIR = TRUSTED_DIR / "prices"