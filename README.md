 Kenya Weather & Climate Data Engineering Pipeline

[![Kenya Weather Daily ETL Pipeline](https://github.com/Wellingtone001/Kenya_weather-/actions/workflows/etl_pipeline.yml/badge.svg)](https://github.com/Wellingtone001/Kenya_weather-/actions/workflows/etl_pipeline.yml)

 Live Interactive Dashboard
[![Streamlit App](https://streamlit.io)](https://weather3b.streamlit.app/)

[Launch the Kenya Weather ETL Dashboard](https://weather3b.streamlit.app/)


Automated Data Ingestion | Python | Snowflake | ETL | Cloud | CI/CD

An end-to-end cloud data engineering pipeline that collects hourly weather forecast data for five major Kenyan cities, transforms raw meteorological data into standardized analytical records, and loads the data into Snowflake for downstream analytics.

The pipeline is designed around **automation, data consistency, idempotency, and analytical accessibility**, demonstrating how raw external API data can be transformed into reliable, warehouse-ready datasets.

 Project Overview

Weather data is frequently distributed through external APIs in semi-structured formats such as JSON. While this data is valuable for analysis, it is not immediately suitable for reliable analytical workloads without proper ingestion, transformation, standardization, storage, and orchestration.

This project implements an automated ETL pipeline that addresses these challenges by:

- Extracting hourly weather forecasts from the MET Norway API.
- Ingesting weather data for five Kenyan cities.
- Standardizing timestamps to East Africa Time (EAT).
- Transforming semi-structured API responses into structured analytical records.
- Loading data into Snowflake using an idempotent `MERGE` operation.
- Automating pipeline execution through GitHub Actions.
- Exposing warehouse-ready data through analytical views.

The project demonstrates the design and implementation of a modern data pipeline, from an external data source to a cloud data warehouse.
 Business Problem

Weather information can influence decisions across multiple industries in Kenya, including:

- **Agriculture:** Monitoring weather conditions that affect farming activities.
- **Transportation:** Understanding weather conditions that may influence road travel.
- **Retail:** Exploring relationships between weather and consumer demand.
- **Logistics:** Supporting weather-aware operational planning.
- **Business Intelligence:** Comparing weather patterns across geographical locations.

However, raw weather API responses present several challenges:

| Challenge | Engineering Solution |
|---|---|
| Semi-structured JSON responses | Structured extraction and transformation |
| Different timezone representations | Standardization to East Africa Time |
| Inconsistent raw data formats | Data normalization using Python and Pandas |
| Repeated pipeline executions | Idempotent Snowflake MERGE operations |
| Manual data collection | Automated scheduled ingestion |
| Data scattered across API responses | Centralized cloud data warehouse |
| Difficult analytical access | Gold analytical views |

The objective is to build a reliable data foundation that makes weather information easier to query, analyze, and extend.

 Architecture

```text
                  EXTERNAL DATA SOURCE
              ┌─────────────────────────┐
              │     MET Norway API      │
              │   Hourly Forecasts     │
              └────────────┬────────────┘
                           │
                           │ HTTP Request
                           ▼
              ┌─────────────────────────┐
              │    PYTHON - EXTRACT     │
              │                         │
              │ • API Requests          │
              │ • City Coordinates     │
              │ • JSON Extraction      │
              └────────────┬────────────┘
                           │
                           │ Raw API Response
                           ▼
              ┌─────────────────────────┐
              │   PYTHON - TRANSFORM    │
              │                         │
              │ • Flatten JSON         │
              │ • Data Cleaning        │
              │ • Type Standardization  │
              │ • Timezone Conversion  │
              │ • Pandas Processing    │
              └────────────┬────────────┘
                           │
                           │ Structured Records
                           ▼
              ┌─────────────────────────┐
              │   SNOWFLAKE CLOUD DW   │
              │                         │
              │       RAW LAYER         │
              │  Weather Data Storage  │
              └────────────┬────────────┘
                           │
                           │ SQL Transformations
                           ▼
              ┌─────────────────────────┐
              │      GOLD LAYER        │
              │                         │
              │  Analytical Views      │
              │  Business-Ready Data   │
              └────────────┬────────────┘
                           │
                           ▼
              ┌─────────────────────────┐
              │   ANALYTICS & REPORTING│
              │                         │
              │ • Weather Comparisons  │
              │ • Historical Analysis  │
              │ • City-Level Insights  │
              │ • BI Integration       │
              └─────────────────────────┘


             PIPELINE ORCHESTRATION
             ┌─────────────────────────┐
             │     GitHub Actions      │
             │                         │
             │ • Daily Scheduling     │
             │ • Automated Execution  │
             │ • Manual Trigger      │
             │ • Execution Monitoring│
             └─────────────────────────┘
```
 Pipeline Workflow
 1. Extraction — API Ingestion

Technology: Python, Requests, REST API, JSON

The extraction layer connects to the MET Norway weather API and retrieves hourly meteorological forecast data for:

- Murang'a
- Nairobi
- Mombasa
- Kisumu
- Nakuru

The extraction process retrieves API responses and extracts the required weather information for subsequent processing.

#### Engineering considerations

- External API integration.
- HTTP request handling.
- Processing semi-structured JSON.
- Handling multiple geographical locations.
- Separating extraction logic from transformation and loading logic.

Why this matters:Data engineers frequently work with APIs as sources of operational, financial, customer, and environmental data. This layer demonstrates the ability to acquire data from external systems programmatically.

 2. Transformation — Data Standardization
Technology: Python, Pandas, Datetime, Timezone Handling

Raw API responses are transformed into structured records suitable for analytical storage.

The transformation layer performs operations including:

- Extracting relevant weather attributes.
- Converting nested JSON structures into tabular records.
- Standardizing column names and data structures.
- Converting timestamps into the `Africa/Nairobi` timezone.
- Preparing consistent records for warehouse ingestion.

 Timezone standardization

Weather forecasts contain timestamps that may be represented in UTC.

This pipeline standardizes timestamps to East Africa Time, making the data more intuitive for local analysis.

For example:

```text
UTC:  05:00
EAT:  08:00
```

Timezone standardization is particularly important when analyzing weather conditions against local business activities, agricultural operations, or daily reporting periods.

**Why this matters:** Poor timezone handling can introduce incorrect date classifications, misaligned reporting periods, and inaccurate analytical comparisons.

3. Loading — Snowflake Data Warehouse

Technology:** Snowflake, Python Connector, SQL

The transformed dataset is loaded into Snowflake, providing centralized cloud storage for analytical workloads.

The warehouse acts as the central destination for the pipeline's processed weather data.

The loading process uses a Snowflake `MERGE` operation to support idempotent ingestion.
 Idempotent loading

The pipeline is designed so that rerunning the same ingestion process does not unnecessarily create duplicate records for the same logical weather observation.

Instead of blindly inserting every incoming record, the loader identifies existing records using a defined matching key and updates or inserts accordingly.

Conceptually:

```sql
MERGE INTO target_table AS target
USING incoming_data AS source

ON target.city = source.city
AND target.forecast_timestamp = source.forecast_timestamp

WHEN MATCHED THEN
    UPDATE SET ...

WHEN NOT MATCHED THEN
    INSERT (...);
```

*The exact matching conditions depend on the project's implemented uniqueness criteria.*

#### Why idempotency matters

Automated pipelines can be rerun because of:

- Failed executions.
- Network interruptions.
- Manual troubleshooting.
- Scheduled retries.
- Deployment changes.

Without idempotency, repeated executions can create duplicate records and compromise analytical accuracy.

The `MERGE` approach helps maintain data consistency during repeated ingestion.

---
 4. Data Warehousing — RAW and GOLD Layers

The project follows a layered data architecture to separate ingestion from analytical consumption.

RAW Layer

The RAW layer stores ingested weather records.

Its purpose is to:

- Maintain a centralized dataset.
- Provide a foundation for downstream transformations.
- Separate ingestion from analytical logic.
- Support further transformation and data validation.
 GOLD Layer

The GOLD layer exposes analytical-ready datasets through Snowflake views.

These views provide a cleaner interface for downstream SQL queries, reporting, and potential BI integration.

The separation between RAW and GOLD improves maintainability by allowing analytical logic to evolve without changing the ingestion process.

---
5. Orchestration — Automated Pipeline Execution

**Technology:** GitHub Actions, YAML, CI/CD

The pipeline is automated using GitHub Actions.

The workflow supports:

- Scheduled daily execution.
- Manual execution through `workflow_dispatch`.
- Environment-based credential management.
- Automated dependency installation.
- Pipeline execution in a managed runner environment.

The scheduled workflow runs at:

**08:00 AM East Africa Time (EAT)**

Equivalent UTC execution:

*05:00 AM UTC**

The schedule uses GitHub Actions cron configuration.

Automation removes the need for manual execution and enables the pipeline to operate as a recurring data ingestion process.

#### Why orchestration matters

In real-world data engineering, a pipeline is not complete simply because it runs successfully once.

It must also be:

- Scheduled.
- Repeatable.
- Reliable.
- Monitorable.
- Capable of being rerun.
- Configurable for different execution environments.

This project introduces these operational considerations through automated workflow execution.

---
 Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.13 | Pipeline development and orchestration |
| Requests | API communication and data extraction |
| Pandas | Data transformation and normalization |
| MET Norway API | External meteorological data source |
| Snowflake | Cloud data warehouse |
| SQL | Warehouse setup, transformations, and analytics |
| GitHub Actions | Pipeline scheduling and automation |
| Git & GitHub | Version control and project collaboration |
| python-dotenv | Local environment configuration |
| PyArrow | Data processing support |

---
 Repository Structure

```text
kenya-weather-etl-pipeline/
│
├── .github/
│   └── workflows/
│       └── etl_pipeline.yml
│
├── sql/
│   └── setup_snowflake.sql
│
├── src/
│   ├── extract.py
│   ├── transform.py
│   └── load.py
│
├── main.py
│
├── requirements.txt
│
├── .gitignore
│
└── README.md
```
 Code organization

The pipeline is divided into separate responsibilities:

| File | Responsibility |
|---|---|
| `extract.py` | Retrieves weather data from the API |
| `transform.py` | Cleans, normalizes, and structures data |
| `load.py` | Loads transformed records into Snowflake |
| `main.py` | Coordinates the complete ETL execution |
| `etl_pipeline.yml` | Defines automated workflow execution |
| `setup_snowflake.sql` | Creates required warehouse objects |

This separation makes the code easier to maintain, debug, test, and extend.

---
 Security & Configuration

Sensitive credentials are managed through environment variables rather than hardcoded in source code.

Local execution uses a `.env` file, while automated execution uses GitHub Actions Secrets.

Example configuration:

```env
SNOWFLAKE_USER=
SNOWFLAKE_PASSWORD=
SNOWFLAKE_ACCOUNT=
SNOWFLAKE_WAREHOUSE=
SNOWFLAKE_DATABASE=
SNOWFLAKE_SCHEMA=
```

Sensitive configuration files are excluded from version control using `.gitignore`.

For GitHub Actions, the pipeline retrieves credentials from securely configured repository secrets.

This demonstrates an important security practice: separating application code from environment-specific configuration and credentials.

---
Running the Pipeline Locally
 Prerequisites

- Python 3.13
- Git
- Snowflake account
- MET Norway API access
- Snowflake warehouse and database permissions

### Step 1: Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/kenya-weather-etl-pipeline.git

cd kenya-weather-etl-pipeline
```

### Step 2: Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```
Step 4: Configure environment variables

Create a `.env` file in the project root and configure your Snowflake credentials.
 Step 5: Initialize Snowflake

Execute:

```text
sql/setup_snowflake.sql
```

This script initializes the required Snowflake warehouse objects.

### Step 6: Execute the pipeline

```bash
python main.py
```

The pipeline executes the extraction, transformation, and loading stages.

---
Analytical Opportunities

The warehouse provides a foundation for analytical queries across cities and forecast periods.

Potential analyses include:

- Comparing temperature forecasts across Kenyan cities.
- Monitoring rainfall forecasts by location.
- Identifying forecasted weather patterns.
- Comparing humidity levels across regions.
- Analyzing daily weather conditions.
- Tracking forecast changes over time.
- Exploring relationships between weather and business activity.

The GOLD layer provides a starting point for SQL-based analysis and integration with BI tools such as Power BI.

---
 Engineering Concepts Demonstrated

This project demonstrates practical implementation of the following data engineering concepts:

| Concept | Implementation |
|---|---|
| ETL Architecture | Separate extraction, transformation, and loading stages |
| API Ingestion | Retrieval of external REST API data |
| Semi-Structured Data | Processing JSON payloads |
| Data Transformation | Python and Pandas normalization |
| Timezone Management | Standardization to East Africa Time |
| Cloud Data Warehousing | Snowflake data storage |
| Idempotency | MERGE-based loading |
| Layered Architecture | RAW and GOLD data layers |
| Pipeline Orchestration | GitHub Actions scheduling |
| CI/CD | Automated execution through workflow configuration |
| Configuration Management | Environment variables |
| Credential Security | Secrets management |
| Version Control | Git and GitHub |
| Analytical Data Modeling | Gold-layer analytical views |

---
Future Improvements

The project provides a foundation for further data engineering development.

Potential enhancements include:

- Implementing automated data quality checks.
- Adding structured logging and execution metrics.
- Implementing retry logic and exponential backoff for API failures.
- Adding pipeline failure notifications.
- Expanding ingestion to additional Kenyan locations.
- Implementing historical weather data collection.
- Introducing a dedicated staging layer.
- Building dimensional models for analytical reporting.
- Integrating Power BI dashboards.
- Adding automated testing.
- Implementing CI checks for code quality.
- Adding pipeline monitoring and observability.

---
 About This Project

This project was developed as a practical demonstration of modern data engineering principles using Python and Snowflake.

The focus is not simply on collecting weather data, but on designing a pipeline that transforms external data into structured, consistent, reusable, and analytically accessible information.

It demonstrates the practical application of ETL development, cloud data warehousing, data transformation, automation, and data pipeline reliability.

---

**Technologies:** Python | SQL | Snowflake | Pandas | REST APIs | GitHub Actions | ETL | Cloud Data Engineering
