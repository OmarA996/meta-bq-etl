# BigQuery Ads ETL (Baby Steps)

This tiny project loads a sample ads row into **BigQuery** so you can connect **Looker Studio**.
Later, replace the sample with your real Meta/Google Ads pull.

---
## 0) One-time setup (super simple)
1) Install Google Cloud CLI and login:
   ```bash
   gcloud init
   gcloud auth application-default login
   ```
2) Set your project:
   ```bash
   gcloud config set project PROJECT_ID
   ```

---
## 1) Get the code running locally
1) Create a `.env` file next to `main.py` with your settings:
   ```
   PROJECT_ID=YOUR_PROJECT_ID
   BQ_DATASET=ads_reporting
   BQ_TABLE=daily_ad_metrics
   BQ_LOCATION=europe-west1
   ```
2) Install Python deps:
   ```bash
   pip install -r requirements.txt
   ```
3) Run it:
   ```bash
   python main.py
   ```
   What happens:
   - Creates the BigQuery **dataset** (folder) if missing.
   - Creates the **table** with the right columns if missing.
   - Loads one sample row for **yesterday**.

---
## 2) See your data in BigQuery
- Open BigQuery in the Cloud Console → your project → dataset `ads_reporting` → table `daily_ad_metrics`.
- Click **Preview** to see the row.
- Optional test query:
  ```sql
  SELECT date, platform, spend, clicks, impressions
  FROM `PROJECT_ID.ads_reporting.daily_ad_metrics`
  ORDER BY date DESC
  LIMIT 10;
  ```

---
## 3) Connect Looker Studio
1) In Looker Studio → **Create → Data Source → BigQuery**.
2) Pick your `PROJECT_ID` → dataset `ads_reporting` → table `daily_ad_metrics`.
3) Build a simple chart with metrics:
   - CTR = Clicks / Impressions
   - CPC = Spend / Clicks
   - CPM = Spend / Impressions * 1000
   - ROAS = Revenue / Spend

---
## 4) Make it automatic (optional, later)
You can run this daily with **Cloud Run Jobs + Cloud Scheduler**:
1) Build a Docker image:
   ```bash
   gcloud builds submit --tag gcr.io/PROJECT_ID/bq-ads-etl:v1
   ```
2) Create the job:
   ```bash
   gcloud run jobs create bq-ads-etl      --image gcr.io/PROJECT_ID/bq-ads-etl:v1      --region europe-west1      --set-env-vars PROJECT_ID=PROJECT_ID,BQ_DATASET=ads_reporting,BQ_TABLE=daily_ad_metrics,BQ_LOCATION=europe-west1
   ```
3) Give the job BigQuery permissions (one-time):
   ```bash
   SA=$(gcloud run jobs describe bq-ads-etl --region europe-west1 --format='value(template.template.spec.serviceAccountName)')
   gcloud projects add-iam-policy-binding PROJECT_ID      --member="serviceAccount:$SA"      --role="roles/bigquery.dataEditor"
   ```
4) Schedule nightly at 00:20 Cairo:
   ```bash
   gcloud scheduler jobs create http bq-ads-etl-nightly      --schedule="20 0 * * *"      --time-zone="Africa/Cairo"      --uri="$(gcloud run jobs describe bq-ads-etl --region europe-west1 --format='value(uri)')"      --http-method=POST
   ```

---
## 5) Next step: real ads data
- Replace the `fetch_sample_rows()` in `main.py` with your real API call(s) and map fields to the same keys.
- You can batch-load many rows per day — BigQuery handles it efficiently.

✅ That’s it! Run once locally, see your row in BigQuery, then hook up Looker Studio.
