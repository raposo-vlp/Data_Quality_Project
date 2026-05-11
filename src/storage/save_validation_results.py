# %%
import pandas as pd
from datetime import datetime

from src.utils.paths import VALIDATION_DIR
from src.storage.database_storage import save_to_database


def save_validation_results(results: dict, symbol: str):
    """
    Salva resultados de validação em CSV (histórico) + DuckDB
    """

    try:
        folder = VALIDATION_DIR
        folder.mkdir(parents=True, exist_ok=True)

        file_path = folder / "validation_results.csv"

        cross = results.get("cross_source", {})

        # Montar registro
        row = {
            "timestamp": datetime.now(),
            "symbol": symbol,
            "yfinance_price": cross.get("yfinance_price"),
            "finnhub_price": cross.get("finnhub_price"),
            "difference_pct": cross.get("difference_pct"),
            "is_consistent": cross.get("is_consistent"),
        }

        df = pd.DataFrame([row])

        # salvar CSV
        if file_path.exists():
            df.to_csv(
                file_path,
                mode="a",
                header=False,
                index=False,
                encoding="utf-8-sig",
                sep=";",
                float_format="%.6f"
            )
        else:
            df.to_csv(
                file_path,
                index=False,
                encoding="utf-8-sig",
                sep=";",
                float_format="%.6f"
            )

        print(f"[VALIDATION] CSV salvo em: {file_path}")

        # 🔥 AQUI entra o DuckDB
        save_to_database(df, "validation_results")

    except Exception as e:
        print(f"[ERROR] save_validation_results: {e}")
# %%
