"""
Bronze-layer ingestion: load raw claims to Snowflake after PHI scrubbing.
Invoked by the Airflow DAG each night.
"""
import hashlib
import logging
import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv


load_dotenv()
logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)


def hash_col(series: pd.Series) -> pd.Series:
    """Hash a column of PII with SHA-256 (one-way)."""
    return series.astype(str).apply(
        lambda x: hashlib.sha256(x.encode("utf-8")).hexdigest()
    )


def scrub_phi(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for col in ("member_id", "provider_id"):
        if col in df.columns:
            df[f"{col}_hashed"] = hash_col(df[col])
            df.drop(columns=[col], inplace=True)
    return df


def load_to_snowflake(df: pd.DataFrame, table: str):
    try:
        from snowflake.sqlalchemy import URL
        from sqlalchemy import create_engine
    except ImportError:
        log.warning("Snowflake libs not installed; writing to local parquet instead.")
        out = Path(f"data/processed/{table}.parquet")
        out.parent.mkdir(parents=True, exist_ok=True)
        df.to_parquet(out, index=False)
        log.info(f"  Wrote {out}")
        return

    engine = create_engine(URL(
        account=os.environ["SNOWFLAKE_ACCOUNT"],
        user=os.environ["SNOWFLAKE_USER"],
        password=os.environ["SNOWFLAKE_PASSWORD"],
        warehouse=os.environ["SNOWFLAKE_WAREHOUSE"],
        database=os.environ["SNOWFLAKE_DATABASE"],
        schema="BRONZE",
    ))
    df.to_sql(table, engine, if_exists="append", index=False, chunksize=10_000)
    log.info(f"  Loaded {len(df):,} rows to {table}")


def main():
    raw = Path("data/raw/claims.csv")
    if not raw.exists():
        log.error(f"Input file not found: {raw}")
        return

    df = pd.read_csv(raw)
    log.info(f"Read {len(df):,} rows")

    df = scrub_phi(df)
    log.info("PHI scrubbed")

    load_to_snowflake(df, table="claims_raw")


if __name__ == "__main__":
    main()
