# meta-bq-etl

Create a daily ad-metrics table in **BigQuery** with the schema ad reporting actually needs — spend, impressions, clicks, link clicks, add-to-cart, initiate-checkout, purchases, revenue — then point **Looker Studio** at it.

Right now this is a working starter: it provisions the dataset and table idempotently and loads one sample row so you can prove the whole path end-to-end in about five minutes. The Meta Marketing API pull is the next milestone — see [Roadmap](#roadmap).

## Why

Every ad report starts with the same plumbing: get daily spend and funnel metrics into a warehouse without paying per-row for a connector. This repo is that plumbing, in ~100 lines you can read in one sitting.

## Schema

| Field | Type | Notes |
|---|---|---|
| `date` | DATE | required, one row per day per entity |
| `platform` | STRING | required, e.g. `META` |
| `account_id` | STRING | `act_...` |
| `campaign_id` / `adset_id` / `ad_id` | STRING | hierarchy |
| `currency` | STRING | account currency, never mixed across rows |
| `spend` | NUMERIC | |
| `impressions`, `clicks`, `link_clicks` | INT64 | keep both click types — they differ |
| `add_to_cart`, `initiate_checkout`, `purchases` | INT64 | funnel steps |
| `revenue` | NUMERIC | platform-attributed, not verified revenue |

## Quickstart

```bash
pip install -r requirements.txt
gcloud auth application-default login
```

Create `.env`:

```env
PROJECT_ID=your-gcp-project
BQ_DATASET=ads_reporting
BQ_TABLE=daily_ad_metrics
BQ_LOCATION=europe-west1
```

Run it:

```bash
python main.py
```

That creates the dataset and table if missing and appends one sample row for yesterday.

Derived metrics once loaded:

```sql
SELECT
  date,
  SAFE_DIVIDE(clicks, impressions)      AS ctr,
  SAFE_DIVIDE(spend, clicks)            AS cpc,
  SAFE_DIVIDE(spend, impressions) * 1000 AS cpm,
  SAFE_DIVIDE(revenue, spend)           AS roas
FROM `PROJECT.ads_reporting.daily_ad_metrics`
ORDER BY date DESC
LIMIT 30;
```

## Scheduling

`Dockerfile` is included. Build, deploy as a Cloud Run Job, and fire it with Cloud Scheduler — commands are in the original setup notes in the commit history.

## Roadmap

- [ ] Real Meta Marketing API ingest (insights endpoint, `time_increment=1`, level = ad)
- [ ] Incremental loads keyed on `date` + entity id, instead of append-only
- [ ] Backfill window argument (`--since`, `--until`)
- [ ] Rate-limit handling and retry with backoff — the API will 429 you
- [ ] Google Ads as a second source behind the same schema
- [ ] Tests

Contributions welcome. If you run Meta ads and want parity with a specific dashboard, open an issue with the metric you're missing.

## License

MIT — see [LICENSE](LICENSE).
