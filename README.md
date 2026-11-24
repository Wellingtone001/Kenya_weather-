# 🌦️ Kenya Weather & Climate Automated ETL Pipeline (Python + Snowflake)

An end-to-end, idempotent cloud data pipeline that extracts live hourly meteorological data for major Kenyan cities (**Murang'a, Nairobi, Mombasa, Kisumu, and Nakuru**), normalizes timezones to East Africa Time (`Africa/Nairobi`), and upserts structured records into a **Snowflake Cloud Data Warehouse** on an automated daily schedule.

---

# Architecture & Data Flow

```text
[MET Norway REST API] ──(JSON)──> [Python: Extract & Pandas Transform] ──(Snowflake MERGE)──> [Snowflake DW: RAW -> GOLD]
  (5 Kenyan Cities)                 (EAT Timezone & Unit Normalization)    (Zero-Duplicate Upsert)     (Daily Analytical Views)
```

### Tech Stack
* **Language:** Python 3.13 (`requests`, `pandas`, `python-dotenv`, `pyarrow`)
* **Cloud Data Warehouse:** Snowflake (`RAW` staging/ingestion layer + `GOLD` analytical summary views)
* **Orchestration / CI-CD:** GitHub Actions (automated daily cron schedule at `08:00 AM EAT` + manual `workflow_dispatch`)

---

##  Repository Structure

```text
kenya-weather-etl-pipeline/
├── .github/workflows/
│   └── etl_pipeline.yml       # Automated daily GitHub Actions schedule
├── sql/
│   └── setup_snowflake.sql    # Snowflake Warehouse, RAW table & GOLD view DDL
├── src/
│   ├── extract.py             # Fetches live hourly forecasts from MET Norway API
│   ├── transform.py           # Cleans JSON payloads & converts timestamps to EAT
│   └── load.py                # Idempotent Snowflake MERGE upsert loader
├── main.py                    # End-to-end pipeline orchestrator
├── requirements.txt           # Python dependencies
└── .gitignore                 # Excludes .env credentials and virtual environment
```

---

##  How to Run Locally

1. **Clone the repository & activate virtual environment:**
   ```bash
   git clone https://github.com
   cd kenya-weather-etl-pipeline
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. **Configure environment variables:** Create a `.env` file with your Snowflake credentials (`SNOWFLAKE_USER`, `SNOWFLAKE_PASSWORD`, `SNOWFLAKE_ACCOUNT`, `SNOWFLAKE_WAREHOUSE`, `SNOWFLAKE_DATABASE`, `SNOWFLAKE_SCHEMA`).
3. **Initialize Snowflake objects:** Run `sql/setup_snowflake.sql` in your Snowflake worksheet.
4. **Execute the pipeline:**
   ```bash
   python main.py
   ```
