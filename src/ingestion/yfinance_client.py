# %% =========================
# Imports
# =========================

import yfinance as yf
import pandas as pd
from typing import Optional


# %% =========================
# Classe

class YFinanceClient:

    def __init__(self):
        pass


# Método principal
# =========================

    def get_historical_data(
        self,
        symbol: str,
        period: str = "7d",
        interval: str = "1d"
    ) -> Optional[pd.DataFrame]:
        """
        Retorna dados históricos de preço.

        Parâmetros:
            symbol: ticker (ex: AAPL, PETR4.SA)
            period: ex: 7d, 1mo, 3mo
            interval: 1m, 5m, 1h, 1d
        """

        try:
            ticker = yf.Ticker(symbol)
            df = ticker.history(period=period, interval=interval)

            if df.empty:
                print("[WARNING] Nenhum dado retornado pelo yfinance.")
                return None

            # Padronizar colunas (importante pro pipeline)
            df = df.reset_index()

            df = df.rename(columns={
                "Datetime": "timestamp",
                "Date": "timestamp",
                "Open": "open",
                "High": "high",
                "Low": "low",
                "Close": "close",
                "Volume": "volume"
            })

            return df

        except Exception as e:
            print(f"[ERROR] Erro ao buscar dados no yfinance: {e}")
            return None