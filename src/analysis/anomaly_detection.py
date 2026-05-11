# %%
from typing import Optional, Dict, Any, List
import pandas as pd


# %%
def detect_price_drop(
    current_price: float,
    previous_price: float,
    symbol: str,
    threshold: float = -0.02
) -> Optional[Dict[str, Any]]:
    """
    Detecta queda percentual relevante usando histórico persistido.
    """

    if previous_price is None:
        return None

    try:
        pct_change = (current_price - previous_price) / previous_price

        if pct_change <= threshold:
            return {
                "event": "price_drop",
                "symbol": symbol,
                "current_price": float(current_price),
                "previous_price": float(previous_price),
                "pct_change": float(pct_change)
            }

        return None

    except Exception as e:
        print(f"[ERROR] detect_price_drop: {e}")
        return None


# %%
def get_recent_news(news_data: List[Dict], top_n: int = 3) -> List[Dict]:
    """
    Retorna as N notícias mais recentes.
    """

    if not news_data:
        return []

    try:
        df = pd.DataFrame(news_data)

        if df.empty:
            return []

        df = df.sort_values("datetime", ascending=False).head(top_n)

        return df[["headline", "url", "datetime"]].to_dict(orient="records")

    except Exception as e:
        print(f"[ERROR] get_recent_news: {e}")
        return []


# %%
def enrich_with_news(
    anomaly: Dict[str, Any],
    news_data: List[Dict]
) -> Optional[Dict[str, Any]]:
    """
    Adiciona notícias ao evento.
    """

    if anomaly is None:
        return None

    news = get_recent_news(news_data)
    anomaly["news"] = news

    return anomaly