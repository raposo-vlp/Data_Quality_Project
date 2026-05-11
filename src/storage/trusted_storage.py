from datetime import datetime
import pandas as pd

from src.utils.paths import PRICES_DIR
from src.storage.database_storage import save_to_database


def save_trusted_data(
    df: pd.DataFrame,
    validation_results: dict,
    symbol: str
):
    """
    Salva dados já tratados + informações de qualidade
    """

    try:
        if df is None or df.empty:
            print("[WARNING] DataFrame vazio (trusted).")
            return

        # caminho
        folder = PRICES_DIR
        folder.mkdir(parents=True, exist_ok=True)

        file_path = folder / f"{symbol}.csv"

        # validação
        cross = validation_results.get("cross_source", {})
        diff = cross.get("difference_pct")
        is_consistent = cross.get("is_consistent")

        # enrich
        df_out = df.copy()
        df_out["difference_pct"] = diff
        df_out["is_consistent"] = is_consistent
        df_out["validation_timestamp"] = datetime.now()

        # append ou create
        if file_path.exists():
            df_out.to_csv(
                file_path,
                mode="a",
                header=False,
                index=False,
                encoding="utf-8-sig",
                sep=";",
                float_format="%.6f"
            )
        else:
            df_out.to_csv(
                file_path,
                index=False,
                encoding="utf-8-sig",
                sep=";",
                float_format="%.6f"
            )

        print(f"[TRUSTED] Dados salvos em: {file_path}")
        
        # 🔥 AQUI entra o DuckDB
        save_to_database(df_out, "trusted_prices")

    except Exception as e:
        print(f"[ERROR] save_trusted_data: {e}")