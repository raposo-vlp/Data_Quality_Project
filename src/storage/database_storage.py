import duckdb
import pandas as pd

from src.utils.paths import DATA_DIR

DB_PATH = DATA_DIR / "finance_analytics.db"


def save_to_database(df: pd.DataFrame, table_name: str):
    """
    Salva um DataFrame no DuckDB.
    - Cria tabela se não existir
    - Faz append se existir
    """

    if df is None or df.empty:
        print(f"[DATABASE] DataFrame vazio ({table_name})")
        return

    try:
        con = duckdb.connect(str(DB_PATH))

        # registrar dataframe como view temporária
        con.register("temp_df", df)

        # verifica existência da tabela
        table_exists = con.execute(f"""
            SELECT COUNT(*) 
            FROM information_schema.tables 
            WHERE table_name = '{table_name}'
        """).fetchone()[0] > 0

        if not table_exists:
            con.execute(f"""
                CREATE TABLE {table_name} AS
                SELECT * FROM temp_df
            """)
            print(f"[DATABASE] Tabela '{table_name}' criada")

        else:
            con.execute(f"""
                INSERT INTO {table_name}
                SELECT * FROM temp_df
            """)
            print(f"[DATABASE] Append em '{table_name}'")

        con.unregister("temp_df")

    except Exception as e:
        print(f"[DATABASE ERROR] {table_name}: {e}")

    finally:
        con.close()