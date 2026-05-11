from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.utils.task_group import TaskGroup
from datetime import datetime
import pandas as pd

# =========================================================
# IMPORTS DOS MÓDULOS
# =========================================================
from src.ingestion.finnhub_client import FinnhubClient
from src.ingestion.yfinance_client import YFinanceClient
from src.processing.transform import transform_yfinance_data, transform_finnhub_quote, merge_price_data
from src.validation.quality_checks import run_all_checks
from src.analysis.anomaly_detection import detect_price_drop, enrich_with_news
from src.storage.raw_storage import save_raw_finnhub, save_raw_yfinance
from src.storage.save_validation_results import save_validation_results
from src.storage.anomaly_storage import save_anomaly_event
from src.storage.trusted_storage import save_trusted_data
from src.storage.trusted_reader import get_last_trusted_price

SYMBOLS = ["AAPL", "MSFT", "GOOGL", "TSLA"]

# =========================
# FUNÇÃO AUXILIAR
# =========================

def get_group_id(context):
    """Resolve o ID do TaskGroup dinamicamente para evitar KeyError."""
    return context['ti'].task_id.rsplit('.', 1)[0]

# =========================
# TASKS
# =========================

def ingestion_task(symbol, **context):
    finnhub = FinnhubClient()
    yahoo = YFinanceClient()

    quote = finnhub.get_quote(symbol)
    hist = yahoo.get_historical_data(symbol, period="1d", interval="1d")

    context['ti'].xcom_push(key="quote", value=quote)
    context['ti'].xcom_push(key="hist", value=hist.to_json(date_format='iso'))

def raw_task(symbol, **context):
    ti = context['ti']
    group_id = get_group_id(context)
    
    quote = ti.xcom_pull(key="quote", task_ids=f"{group_id}.ingestion")
    hist_json = ti.xcom_pull(key="hist", task_ids=f"{group_id}.ingestion")

    if hist_json:
        hist = pd.read_json(hist_json)
        save_raw_finnhub(quote, symbol)
        save_raw_yfinance(hist, symbol)

def transform_task(symbol, **context):
    ti = context['ti']
    group_id = get_group_id(context)
    
    quote = ti.xcom_pull(key="quote", task_ids=f"{group_id}.ingestion")
    hist_json = ti.xcom_pull(key="hist", task_ids=f"{group_id}.ingestion")

    if hist_json:
        hist = pd.read_json(hist_json)
        df_yahoo = transform_yfinance_data(hist, symbol)
        df_finn = transform_finnhub_quote(quote, symbol)
        df_final = merge_price_data(df_yahoo, df_finn)

        ti.xcom_push(key="df_final", value=df_final.to_json(date_format='iso'))

def validation_task(symbol, **context):
    ti = context['ti']
    group_id = get_group_id(context)
    
    df_json = ti.xcom_pull(key="df_final", task_ids=f"{group_id}.transform")
    if df_json:
        df = pd.read_json(df_json)
        results = run_all_checks(df)
        save_validation_results(results, symbol)
        ti.xcom_push(key="validation", value=results)

def anomaly_task(symbol, **context):
    ti = context['ti']
    group_id = get_group_id(context)
    
    df_json = ti.xcom_pull(key="df_final", task_ids=f"{group_id}.transform")
    if df_json:
        df = pd.read_json(df_json)
        current_price = df.sort_values("timestamp").iloc[-1]["close"]
        previous_price = get_last_trusted_price(symbol)

        event = detect_price_drop(current_price, previous_price, symbol)

        if event:
            finnhub = FinnhubClient()
            news = finnhub.get_company_news(symbol, datetime.now().strftime('%Y-%m-%d'), datetime.now().strftime('%Y-%m-%d'))
            event = enrich_with_news(event, news)
            ti.xcom_push(key="event", value=event)

def trusted_task(symbol, **context):
    ti = context['ti']
    group_id = get_group_id(context)
    
    df_json = ti.xcom_pull(key="df_final", task_ids=f"{group_id}.transform")
    results = ti.xcom_pull(key="validation", task_ids=f"{group_id}.validation")
    event = ti.xcom_pull(key="event", task_ids=f"{group_id}.anomaly")

    if df_json and results:
        df = pd.read_json(df_json)
        save_trusted_data(df, results, symbol)
        if event:
            save_anomaly_event(event)

# =========================
# DAG
# =========================

with DAG(
    dag_id="data_quality_pipeline_multi_symbol",
    start_date=datetime(2026, 1, 1),
    schedule_interval="30 23 * * 1-5",
    catchup=False,
    tags=['finance']
) as dag:

    for symbol in SYMBOLS:
        with TaskGroup(group_id=f"process_{symbol}") as symbol_group:
            
            args = {"symbol": symbol}

            ingestion = PythonOperator(
                task_id="ingestion",
                python_callable=ingestion_task,
                op_kwargs=args
            )

            raw = PythonOperator(
                task_id="raw",
                python_callable=raw_task,
                op_kwargs=args
            )

            transform = PythonOperator(
                task_id="transform",
                python_callable=transform_task,
                op_kwargs=args
            )

            validation = PythonOperator(
                task_id="validation",
                python_callable=validation_task,
                op_kwargs=args
            )

            anomaly = PythonOperator(
                task_id="anomaly",
                python_callable=anomaly_task,
                op_kwargs=args
            )

            trusted = PythonOperator(
                task_id="trusted",
                python_callable=trusted_task,
                op_kwargs=args
            )

            # Dependências
            ingestion >> raw >> transform >> validation >> anomaly >> trusted