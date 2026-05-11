# %%
import pandas as pd
from src.utils.paths import PRICES_DIR


def get_last_trusted_price(symbol: str):
    """
    Retorna o último preço 'close' salvo no trusted.
    """

    try:
        file_path = PRICES_DIR / f"{symbol}.csv"

        if not file_path.exists():
            print(f"[INFO] Arquivo trusted não encontrado para {symbol}")
            return None

        df = pd.read_csv(file_path, sep=";")

        if df.empty:
            return None

        df["timestamp"] = pd.to_datetime(df["timestamp"])
        df = df.sort_values("timestamp")

        last_row = df.iloc[-1]

        return float(last_row["close"])

    except Exception as e:
        print(f"[ERROR] get_last_trusted_price: {e}")
        return None