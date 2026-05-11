from src.utils.paths import RAW_DIR
from datetime import datetime
import json
import pandas as pd


def _build_path(source: str, symbol: str):
    path = RAW_DIR / source / symbol
    path.mkdir(parents=True, exist_ok=True)
    return path


def save_raw_finnhub(data: dict, symbol: str):
    try:
        folder = _build_path("finnhub", symbol)

        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        file_path = folder / f"{timestamp}.json"

        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        print(f"[RAW] Finnhub salvo em: {file_path}")

    except Exception as e:
        print(f"[ERROR] save_raw_finnhub: {e}")


def save_raw_yfinance(df: pd.DataFrame, symbol: str):
    try:
        if df is None or df.empty:
            print("[WARNING] DataFrame vazio (yfinance RAW).")
            return

        folder = _build_path("yfinance", symbol)

        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        file_path = folder / f"{timestamp}.csv"

        df.to_csv(
            file_path,
            index=False,
            encoding="utf-8-sig",
            sep=";"
        )

        print(f"[RAW] YFinance salvo em: {file_path}")

    except Exception as e:
        print(f"[ERROR] save_raw_yfinance: {e}")