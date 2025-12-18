from __future__ import annotations

from datetime import datetime
import csv
import hashlib
import os

import psycopg2
from psycopg2.extras import execute_values

from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator

CSV_PATH = "/opt/airflow/data/agriculture_dataset.csv"
DB_DSN = "postgresql://airflow:airflow@postgres:5432/airflow"

STAGING_SCHEMA = "staging"
STAGING_TABLE = "agriculture_dataset_stg"

DBT_DIR = "/opt/airflow/dbt_project"
DBT_LOG_DIR = "/opt/airflow/logs/dbt"
DBT_TARGET_DIR = "/opt/airflow/logs/dbt_target"

def create_staging_table():
    ddl = f"""
    CREATE SCHEMA IF NOT EXISTS {STAGING_SCHEMA};

    CREATE TABLE IF NOT EXISTS {STAGING_SCHEMA}.{STAGING_TABLE} (
      farm_id TEXT,
      crop_type TEXT,
      farm_area_acres NUMERIC,
      irrigation_type TEXT,
      fertilizer_used_tons NUMERIC,
      pesticide_used_kg NUMERIC,
      yield_tons NUMERIC,
      soil_type TEXT,
      season TEXT,
      water_usage_cubic_meters NUMERIC,
      row_hash TEXT PRIMARY KEY,
      loaded_at TIMESTAMPTZ DEFAULT NOW()
    );
    """
    with psycopg2.connect(DB_DSN) as conn:
        with conn.cursor() as cur:
            cur.execute(ddl)


def ingest_csv_idempotent():
    if not os.path.exists(CSV_PATH):
        raise FileNotFoundError(f"CSV tidak ditemukan: {CSV_PATH}")

    with psycopg2.connect(DB_DSN) as conn:
        with conn.cursor() as cur:
            cur.execute(f"SELECT COUNT(*) FROM {STAGING_SCHEMA}.{STAGING_TABLE}")
            before = cur.fetchone()[0]

    rows = []
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            farm_id = r["Farm_ID"].strip()
            crop_type = r["Crop_Type"].strip()
            farm_area_acres = float(r["Farm_Area(acres)"])
            irrigation_type = r["Irrigation_Type"].strip()
            fertilizer_used_tons = float(r["Fertilizer_Used(tons)"])
            pesticide_used_kg = float(r["Pesticide_Used(kg)"])
            yield_tons = float(r["Yield(tons)"])
            soil_type = r["Soil_Type"].strip()
            season = r["Season"].strip()
            water_usage_cubic_meters = float(r["Water_Usage(cubic meters)"])

            key = "|".join(map(str, [
                farm_id, crop_type, farm_area_acres, irrigation_type,
                fertilizer_used_tons, pesticide_used_kg, yield_tons,
                soil_type, season, water_usage_cubic_meters
            ]))
            row_hash = hashlib.md5(key.encode("utf-8")).hexdigest()

            rows.append((
                farm_id, crop_type, farm_area_acres, irrigation_type,
                fertilizer_used_tons, pesticide_used_kg, yield_tons,
                soil_type, season, water_usage_cubic_meters,
                row_hash
            ))

    insert_sql = f"""
    INSERT INTO {STAGING_SCHEMA}.{STAGING_TABLE} (
      farm_id, crop_type, farm_area_acres, irrigation_type,
      fertilizer_used_tons, pesticide_used_kg, yield_tons,
      soil_type, season, water_usage_cubic_meters,
      row_hash
    ) VALUES %s
    ON CONFLICT (row_hash) DO NOTHING;
    """

    with psycopg2.connect(DB_DSN) as conn:
        with conn.cursor() as cur:
            execute_values(cur, insert_sql, rows, page_size=200)

    with psycopg2.connect(DB_DSN) as conn:
        with conn.cursor() as cur:
            cur.execute(f"SELECT COUNT(*) FROM {STAGING_SCHEMA}.{STAGING_TABLE}")
            after = cur.fetchone()[0]

    print(f"[Mission1] staging row_count before={before}, after={after}, inserted={after-before}")


with DAG(
    dag_id="eratani_pipeline",
    start_date=datetime(2025, 12, 17),
    schedule="0 6 * * *",   # 06:00 UTC
    catchup=False,
    tags=["eratani", "dbt"],
) as dag:

    t_create = PythonOperator(
        task_id="create_staging_table",
        python_callable=create_staging_table,
    )

    t_ingest = PythonOperator(
        task_id="ingest_csv_to_staging_idempotent",
        python_callable=ingest_csv_idempotent,
    )

    t_dbt_run = BashOperator(
    task_id="dbt_run",
    bash_command=(
        f"mkdir -p {DBT_LOG_DIR} {DBT_TARGET_DIR} && "
        f"export DBT_LOG_PATH={DBT_LOG_DIR} && "
        f"export DBT_TARGET_PATH={DBT_TARGET_DIR} && "
        f"cd {DBT_DIR} && dbt run"
    ),
    )

    t_dbt_test = BashOperator(
    task_id="dbt_test",
    bash_command=(
        f"mkdir -p {DBT_LOG_DIR} {DBT_TARGET_DIR} && "
        f"export DBT_LOG_PATH={DBT_LOG_DIR} && "
        f"export DBT_TARGET_PATH={DBT_TARGET_DIR} && "
        f"cd {DBT_DIR} && dbt test"
    ),
    )

