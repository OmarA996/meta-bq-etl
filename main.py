import os
from datetime import date, timedelta
from typing import List, Dict

from google.cloud import bigquery
from google.cloud.bigquery import SchemaField
try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

PROJECT_ID  = os.getenv("PROJECT_ID") or ""
BQ_DATASET  = os.getenv("BQ_DATASET", "ads_reporting")
BQ_TABLE    = os.getenv("BQ_TABLE", "daily_ad_metrics")
BQ_LOCATION = os.getenv("BQ_LOCATION", "europe-west1")

if not PROJECT_ID:
    raise RuntimeError("Set PROJECT_ID in env or .env file")

client = bigquery.Client(project=PROJECT_ID)

SCHEMA: List[SchemaField] = [
    SchemaField("date", "DATE", mode="REQUIRED"),
    SchemaField("platform", "STRING", mode="REQUIRED"),
    SchemaField("account_id", "STRING"),
    SchemaField("campaign_id", "STRING"),
    SchemaField("adset_id", "STRING"),
    SchemaField("ad_id", "STRING"),
    SchemaField("currency", "STRING"),
    SchemaField("spend", "NUMERIC"),
    SchemaField("impressions", "INT64"),
    SchemaField("clicks", "INT64"),
    SchemaField("link_clicks", "INT64"),
    SchemaField("add_to_cart", "INT64"),
    SchemaField("initiate_checkout", "INT64"),
    SchemaField("purchases", "INT64"),
    SchemaField("revenue", "NUMERIC"),
]

def ensure_dataset_and_table():
    ds_id = f"{PROJECT_ID}.{BQ_DATASET}"
    try:
        ds = client.get_dataset(ds_id)
    except Exception:
        dataset = bigquery.Dataset(ds_id)
        dataset.location = BQ_LOCATION
        ds = client.create_dataset(dataset, exists_ok=True)
        print(f"Created dataset {ds_id} in {BQ_LOCATION}")

    table_id = f"{PROJECT_ID}.{BQ_DATASET}.{BQ_TABLE}"
    table = bigquery.Table(table_id, schema=SCHEMA)
    table = client.create_table(table, exists_ok=True)
    print(f"Ensured table {table_id}")

def fetch_sample_rows(target_date: date) -> List[Dict]:
    return [{
        "date": target_date.isoformat(),
        "platform": "META",
        "account_id": "act_123",
        "campaign_id": "cmp_111",
        "adset_id": "set_222",
        "ad_id": "ad_333",
        "currency": "EGP",
        "spend": 150.75,
        "impressions": 12000,
        "clicks": 420,
        "link_clicks": 390,
        "add_to_cart": 35,
        "initiate_checkout": 22,
        "purchases": 9,
        "revenue": 2800.00
    }]

def insert_rows(rows: List[Dict]):
    table_id = f"{PROJECT_ID}.{BQ_DATASET}.{BQ_TABLE}"
    job = client.load_table_from_json(
        rows,
        table_id,
        job_config=bigquery.LoadJobConfig(schema=SCHEMA, write_disposition="WRITE_APPEND")
    )
    job.result()
    print(f"Inserted {len(rows)} rows into {table_id}")

def main():
    ensure_dataset_and_table()
    yday = date.today() - timedelta(days=1)
    rows = fetch_sample_rows(yday)
    insert_rows(rows)
    print(f"ETL done for {yday}")

if __name__ == "__main__":
    main()
