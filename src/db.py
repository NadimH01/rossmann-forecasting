import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import URL, create_engine

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

engine = create_engine(
    URL.create(
        "postgresql+psycopg",
        username="postgres",
        password=os.environ["DB_PASSWORD"],
        host="localhost",
        port=5432,
        database="rossmann",
    )
)

if __name__ == "__main__":
    query = """
        SELECT COUNT(*) AS training_rows
        FROM fact_sales
        WHERE is_open = 1 AND sales > 0
    """
    print(pd.read_sql(query, engine))