# %%
import pandas as pd
from typing import Dict, Optional


# %%
# Schema padrão
# =========================

STANDARD_COLUMNS = [
    "timestamp",
    "open",
    "high",
    "low",
    "close",
    "volume",
    "source",
    "symbol"
]


# %%
# YFINANCE → TRANSFORM
# =========================

def transform_yfinance_data(
    df: pd.DataFrame,
    symbol: str
) -> Optional[pd.DataFrame]:
    """
    Transforma dados do yfinance para o schema padrão com correção de timezone.
    """
    if df is None or df.empty:
        print("[WARNING] DataFrame vazio (yfinance).")
        return None

    try:
        df = df.copy()

        # Reset index caso o timestamp esteja no index (comum no yfinance)
        if df.index.name in ["Date", "Datetime"]:
            df = df.reset_index()

        # Garantir coluna timestamp
        if "Datetime" in df.columns:
            df.rename(columns={"Datetime": "timestamp"}, inplace=True)
        elif "Date" in df.columns:
            df.rename(columns={"Date": "timestamp"}, inplace=True)

        # Padronizar nomes
        df.rename(columns={
            "Open": "open",
            "High": "high",
            "Low": "low",
            "Close": "close",
            "Volume": "volume"
        }, inplace=True)

        # 1. TRATAMENTO DE TIMESTAMP: Converte para UTC e remove a informação de fuso
        # Isso garante que 20:00 UTC seja 20:00 no seu DataFrame
        df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True).dt.tz_localize(None)

        # 2. LIMPEZA DE NÚMEROS: Garante float e arredonda (evita os pontos extras da imagem)
        cols_finance = ["open", "high", "low", "close"]
        for col in cols_finance:
            df[col] = pd.to_numeric(df[col], errors='coerce').round(2)

        # Adicionar metadados
        df["source"] = "yfinance"
        df["symbol"] = symbol

        # Selecionar apenas colunas padrão
        df = df[["timestamp", "open", "high", "low", "close", "volume", "source", "symbol"]]

        return df

    except Exception as e:
        print(f"[ERROR] Transform yfinance: {e}")
        return None


# FINNHUB QUOTE → TRANSFORM
# =========================

def transform_finnhub_quote(
    data: Dict,
    symbol: str
) -> Optional[pd.DataFrame]:
    """
    Transforma resposta do endpoint /quote em DataFrame padrão sincronizado.
    """
    if data is None or not data.get("t"):
        print("[WARNING] Dados vazios ou sem timestamp (finnhub quote).")
        return None

    try:
        # 1. TIMESTAMP: 'unit="s"' porque o Finnhub envia Unix Timestamp
        ts = pd.to_datetime(data.get("t"), unit="s", utc=True).tz_localize(None)

        df = pd.DataFrame([{
            "timestamp": ts,
            "open": round(float(data.get("o", 0)), 2),
            "high": round(float(data.get("h", 0)), 2),
            "low": round(float(data.get("l", 0)), 2),
            "close": round(float(data.get("c", 0)), 2),
            "volume": data.get("v", None), # Alguns planos do Finnhub trazem volume no quote como 'v'
            "source": "finnhub",
            "symbol": symbol
        }])

        return df

    except Exception as e:
        print(f"[ERROR] Transform finnhub quote: {e}")
        return None


# %%
# FINNHUB NEWS → TRANSFORM
# =========================

def transform_finnhub_news(
    data: list,
    symbol: str
) -> Optional[pd.DataFrame]:
    """
    Transforma notícias em DataFrame estruturado.
    """

    if not data:
        print("[WARNING] Nenhuma notícia encontrada.")
        return None

    try:
        df = pd.DataFrame(data)

        df = df[["datetime", "headline", "source", "url"]]

        df.rename(columns={
            "datetime": "timestamp",
            "headline": "title"
        }, inplace=True)

        df["timestamp"] = pd.to_datetime(df["timestamp"], unit="s", utc=True).tz_localize(None)
        df["symbol"] = symbol

        return df

    except Exception as e:
        print(f"[ERROR] Transform news: {e}")
        return None


# %%
# CONCATENAÇÃO
# =========================

def merge_price_data(
    df_yahoo: pd.DataFrame,
    df_finnhub: pd.DataFrame
) -> Optional[pd.DataFrame]:
    """
    Junta dados das duas fontes.
    """

    try:
        if df_yahoo is None or df_finnhub is None:
            print("[ERROR] Um dos DataFrames é None.")
            return None
        df = pd.concat([df_yahoo, df_finnhub], ignore_index=True)

        # 3. CRIAR A CHAVE DE DATA (O que resolve seu problema no SQL)
        df['reference_date'] = df['timestamp'].dt.date

        # Ordenar por tempo
        df.sort_values("timestamp", inplace=True)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        return df

    except Exception as e:
        print(f"[ERROR] Merge data: {e}")
        return None