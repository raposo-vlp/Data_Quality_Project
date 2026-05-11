# %%
import pandas as pd
from typing import Dict, Any, Optional


# %%
# 1. CHECK BÁSICO
# =========================

def check_basic_quality(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Valida qualidade básica dos dados.
    """
    results = {}

    if df is None or df.empty:
        return {"status": "error", "message": "DataFrame vazio"}

    # Nulls
    null_counts = df.isnull().sum()
    results["nulls"] = {k: int(v) for k, v in null_counts.items()}

    # Preços negativos
    negative_prices = df[
        (df["open"] < 0) |
        (df["high"] < 0) |
        (df["low"] < 0) |
        (df["close"] < 0)
    ]

    results["negative_prices_count"] = len(negative_prices)

    # Timestamp nulo
    results["null_timestamps"] = int(df["timestamp"].isnull().sum())

    return {
        "status": "ok",
        "details": results
    }


# %%
# 2. CONSISTÊNCIA INTERNA
# =========================

def check_price_consistency(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Valida consistência OHLC.
    """
    if df is None or df.empty:
        return {"status": "error", "message": "DataFrame vazio"}

    inconsistent = df[
        (df["low"] > df["close"]) |
        (df["high"] < df["close"]) |
        (df["low"] > df["high"])
    ]

    return {
        "status": "ok",
        "inconsistencies": len(inconsistent)
    }


# %%
# 3. VALIDAÇÃO CRUZADA 🔥
# =========================

def check_cross_source_price(
    df: pd.DataFrame,
    threshold: float = 0.05
) -> Dict[str, Any]:
    """
    Compara último valor do yfinance vs finnhub.
    """

    if df is None or df.empty:
        return {"status": "error", "message": "DataFrame vazio"}

    try:
        df_yahoo = df[df["source"] == "yfinance"]
        df_finn = df[df["source"] == "finnhub"]

        if df_yahoo.empty or df_finn.empty:
            return {"status": "error", "message": "Fontes insuficientes"}

        # Últimos registros
        last_yahoo = df_yahoo.sort_values("timestamp").iloc[-1]
        last_finn = df_finn.sort_values("timestamp").iloc[-1]

        yahoo_price = last_yahoo["close"]
        finnhub_price = last_finn["close"]

        # Diferença percentual
        diff = abs(finnhub_price - yahoo_price) / yahoo_price

        return {
            "status": "ok",
            "yfinance_price": float(yahoo_price),
            "finnhub_price": float(finnhub_price),
            "difference_pct": float(diff),
            "threshold": threshold,
            "is_consistent": bool(diff <= threshold)
        }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }


# %%
# PIPELINE DE VALIDAÇÃO
# =========================

def run_all_checks(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Executa todas as validações.
    """

    return {
        "basic": check_basic_quality(df),
        "consistency": check_price_consistency(df),
        "cross_source": check_cross_source_price(df)
    }