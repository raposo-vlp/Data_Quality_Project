docker exec -it airflow airflow users create --username admin --firstname admin --lastname admin --role Admin --email admin@email.com --password admin

# %%

import os
from src.ingestion.finnhub_client import FinnhubClient
from src.ingestion.yfinance_client import YFinanceClient

finnhub = FinnhubClient()
yahoo = YFinanceClient()

# Finnhub → preço atual
quote = finnhub.get_quote("AAPL")

# Yahoo → histórico
hist = yahoo.get_historical_data("AAPL", period="1d", interval="1d")

print(quote)
print('/n ==================================')
print(hist.head())

# %%
from src.processing.transform import (
    transform_yfinance_data,
    transform_finnhub_quote,
    merge_price_data
)

# Transformar
df_yahoo = transform_yfinance_data(hist, "AAPL")
df_finn = transform_finnhub_quote(quote, "AAPL")

# Unir
df_final = merge_price_data(df_yahoo, df_finn)

print(df_final.head())
# %%
# Nomes dos arquivos
downloads_path = os.path.join(os.path.expanduser("~"), "Downloads")


file_yahoo = os.path.join(downloads_path, "yfinance_data.csv")
file_finn = os.path.join(downloads_path, "finnhub_quote.csv")
file_final = os.path.join(downloads_path, "merged_data.csv")

# Salvar CSVs
if df_yahoo is not None:
    df_yahoo.to_csv(file_yahoo, index=False, encoding="utf-8-sig")

if df_finn is not None:
    df_finn.to_csv(file_finn, index=False, encoding="utf-8-sig")

if df_final is not None:
    df_final.to_csv(file_final, index=False, encoding="utf-8-sig")

print("Arquivos salvos em:", downloads_path)

# %%
from src.validation.quality_checks import run_all_checks
# %%
results = run_all_checks(df_final)

print(results)
# %%
from src.storage.save_validation_results import save_validation_results

save_validation_results(results, "AAPL")
# %%
from src.storage.raw_storage import save_raw_finnhub, save_raw_yfinance
# 2. RAW
save_raw_finnhub(quote, "AAPL")
save_raw_yfinance(hist, "AAPL")
# %%
from src.storage.trusted_storage import save_trusted_data
# 5. TRUSTED
save_trusted_data(df_final, results, "AAPL")
# %%
# %%
from src.storage.trusted_reader import get_last_trusted_price
from src.analysis.anomaly_detection import detect_price_drop, enrich_with_news
from src.storage.anomaly_storage import save_anomaly_event

# símbolo
symbol = "AAPL"

# preço atual (do df_final)
current_price = df_final.sort_values("timestamp").iloc[-1]["close"]

# preço anterior (persistido)
previous_price = get_last_trusted_price(symbol)

# detectar anomalia
event = detect_price_drop(
    current_price=current_price,
    previous_price=previous_price,
    symbol=symbol
)

# enriquecer com notícias (se houver evento)
if event:
    news_data = finnhub.get_company_news(symbol)
    event = enrich_with_news(event, news_data)

# salvar evento
save_anomaly_event(event)
# %%
