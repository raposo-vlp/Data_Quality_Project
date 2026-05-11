# %%
import pandas as pd
from datetime import datetime

from src.utils.paths import TRUSTED_DIR
from src.storage.database_storage import save_to_database


def save_anomaly_event(event: dict):
    """
    Salva evento de anomalia com notícias.
    """

    if event is None:
        return

    try:
        folder = TRUSTED_DIR
        folder.mkdir(parents=True, exist_ok=True)

        file_path = folder / "anomaly_events.csv"

        row = {
            "timestamp": datetime.now(),
            "symbol": event.get("symbol"),
            "event": event.get("event"),
            "current_price": event.get("current_price"),
            "previous_price": event.get("previous_price"),
            "pct_change": event.get("pct_change"),
        }

        news = event.get("news", [])

        for i in range(3):
            if i < len(news):
                row[f"news_{i+1}_title"] = news[i].get("headline")
                row[f"news_{i+1}_url"] = news[i].get("url")
            else:
                row[f"news_{i+1}_title"] = None
                row[f"news_{i+1}_url"] = None

        df = pd.DataFrame([row])

        # append ou create
        if file_path.exists():
            df.to_csv(
                file_path,
                mode="a",
                header=False,
                index=False,
                encoding="utf-8-sig",
                sep=";"
            )
        else:
            df.to_csv(
                file_path,
                index=False,
                encoding="utf-8-sig",
                sep=";"
            )

        print(f"[ANOMALY] Evento salvo em: {file_path}")
        
        save_to_database(df, "anomaly_events")

    except Exception as e:
        print(f"[ERROR] save_anomaly_event: {e}")