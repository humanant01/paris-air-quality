import airbase
from google.cloud import bigquery
import pandas as pd
import glob
import os
import argparse

def extract():
    client = airbase.AirbaseClient()
    request = client.request("Verified", "FR", poll="PM2.5")
    request.download(dir="data/raw", skip_existing=True)

def loan_and_clean(filepath):
    df = pd.read_parquet(filepath)
    df = df[df['Validity'] == 1].copy()
    df['Value'] = df['Value'].astype(float)
    return df

def combine_and_stage():
    files = glob.glob("data/raw/**/*.parquet", recursive=True)
    dfs = [loan_and_clean(f) for f in files]
    combined = pd.concat(dfs, ignore_index=True)

    print(combined.shape)
    print(combined['Samplingpoint'].nunique())

    os.makedirs("data/staging", exist_ok=True)
    combined.to_parquet("data/staging/pm25_fr_combined.parquet", index=False)

def load_to_bigquery():
    client_bq = bigquery.Client()
    table_id = "paris-air-quality-502107.staging.pm25_fr_raw"
    job_config = bigquery.LoadJobConfig(
        source_format=bigquery.SourceFormat.PARQUET,
        write_disposition="WRITE_TRUNCATE",
    )

    with open("data/staging/pm25_fr_combined.parquet", "rb") as source_file:
        load_job = client_bq.load_table_from_file(
            source_file, table_id, job_config=job_config
        )

    load_job.result()
    print(f"Loaded {load_job.output_rows} rows into {table_id}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--stage",
        choices=["extract", "combine", "load", "all"],
        default="all",
    )
    args = parser.parse_args()

    if args.stage in ("extract", "all"):
        extract()
    if args.stage in ("combine", "all"):
        combine_and_stage()
    if args.stage in ("load", "all"):
        load_to_bigquery()