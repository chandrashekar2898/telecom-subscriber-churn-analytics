# Telecom Subscriber Usage & Churn Analytics: Medallion Architecture with Lakeflow Spark Declarative Pipelines

An end-to-end telecom data engineering pipeline on **Azure Databricks**, built with **Lakeflow Spark Declarative Pipelines (Python)**, **PySpark**, and the **Medallion Architecture** (Bronze → Silver → Gold). It transforms four raw telecom CSV datasets into trusted, business-ready analytics tables for subscriber churn, usage, revenue, network quality, and customer support, with data-quality tracking and reconciliation across layers.

  <img width="2152" height="1888" alt="architecture png" src="https://github.com/user-attachments/assets/4ede45a2-7a89-4320-bf55-f00e796c854b" />


## Table of Contents

- [Business Problem](#business-problem)
- [Architecture](#architecture)
- [Pipeline Lineage](#pipeline-lineage)
- [Tech Stack](#tech-stack)
- [Dataset](#dataset)
- [Repository Structure](#repository-structure)
- [Layer Details](#layer-details)
- [Data Quality Rules](#data-quality-rules)
- [Reconciliation](#reconciliation)
- [How to Run](#how-to-run)
- [Business Requirements Coverage](#business-requirements-coverage)
- [Key Learnings](#key-learnings)
- [Future Improvements](#future-improvements)
- [License](#license)

## Business Problem

A mobile telecom operator provides prepaid and postpaid services to subscribers across Delhi, Mumbai, and Chennai. Subscriber information, mobile usage, plans, and customer-support tickets are maintained in separate datasets. Because these datasets contain duplicates, missing values, invalid dates, and inconsistent statuses, generating reliable churn and business reports becomes difficult.

**Goal:** Build a repeatable, managed data engineering pipeline that preserves raw telecom data, cleans and validates records, separates valid and rejected data, and publishes trusted Gold tables for subscriber churn, usage, revenue, network quality, and customer-support analysis.

## Architecture

`plans.csv`, `subscribers.csv`, `usage.csv`, `tickets.csv` → **Bronze** (raw, traceable) → **Silver** (cleaned, validated, valid + rejected) → **Gold** (business aggregates) → Databricks AI/BI Dashboard

| Layer | Purpose | Key actions |
|-------|---------|-------------|
| Bronze | Preserve source data | Ingest four CSV files using Auto Loader, retain original source values, add ingestion metadata |
| Silver | Improve data quality and consistency | Clean data, standardize values, cast data types, validate records, separate valid and rejected records |
| Gold | Serve business questions | Generate subscriber churn, usage, revenue, ticket, and churn-driver analytics |

## Pipeline Lineage
<img width="2569" height="1600" alt="pipeline_lineage png" src="https://github.com/user-attachments/assets/a92a4d02-8427-4acb-a087-5ce7e906a22e" />

| Object | Type | Description |
|--------|------|-------------|
| `bronze_plans` | Streaming table | Raw ingested telecom plan records |
| `bronze_subscribers` | Streaming table | Raw subscriber master records |
| `bronze_usage` | Streaming table | Raw monthly subscriber usage records |
| `bronze_tickets` | Streaming table | Raw customer-support ticket records |
| `silver_plans` | Materialized view | Cleaned and validated plan records |
| `silver_subscribers` | Materialized view | Cleaned and validated subscriber records |
| `silver_usage` | Materialized view | Cleaned and validated usage records |
| `silver_tickets` | Materialized view | Cleaned and validated ticket records |
| `gold_churn_summary` | Materialized view | Subscriber counts, churn rates, and churn reasons |
| `gold_usage_summary` | Materialized view | Data, voice, revenue, and dropped-call analytics |
| `gold_ticket_summary` | Materialized view | Ticket volume, status, and resolution analytics |
| `gold_churn_drivers` | Materialized view | Churn analysis by ticket and network-quality bands |

The pipeline also maintains separate Silver rejected tables for records that fail validation. Lakeflow Spark Declarative Pipelines automatically resolves dependencies between datasets.

## Tech Stack

- Azure Databricks
- Lakeflow Spark Declarative Pipelines (Python)
- Python / PySpark
- Delta Lake
- Unity Catalog (Volumes)
- Databricks Workflows
- Databricks AI/BI Dashboard
- SQL

## Dataset

Synthetic telecom subscriber dataset covering **January to June 2026**, with subscriber information from **Delhi, Mumbai, and Chennai**. The project uses four CSV files containing plan details, subscriber master data, monthly usage, and customer-support tickets.

| Source File | Rows | Columns | Description |
|-------------|-----:|--------:|-------------|
| `plans.csv` | 8 | 7 | Prepaid and postpaid plan information |
| `subscribers.csv` | 910 | 9 | Subscriber master data, including churn details |
| `usage.csv` | 4,787 | 8 | Monthly data, voice, SMS usage, and billing |
| `tickets.csv` | 1,293 | 7 | Customer-support ticket information |

> The dataset is synthetic and was created for learning and analytics purposes. It does not contain real subscriber information.

## Repository Structure

```text
├── README.md
├── data/
│   ├── plans.csv
│   ├── subscribers.csv
│   ├── usage.csv
│   └── tickets.csv
├── pipeline/
│   └── telecom_subscriber_churn_pipeline.py
├── validation/
│   └── reconciliation_checks.sql
├── docs/
│   ├── data_quality_rules.md
│   ├── business_questions.md
│   └── reconciliation.md
├── images/
│   ├── architecture.png
│   ├── pipeline_lineage.png
│   └── dashboard/
└── LICENSE
```

## Layer Details

### Bronze

- Reads all four CSV files from a Unity Catalog Volume using Auto Loader (`cloudFiles`).
- Preserves original source values without cleaning or standardization.
- Keeps source columns as strings during raw ingestion.
- Adds `ingestion_timestamp` and `source_file_name` metadata.
- Stores ingested data as Delta streaming tables.

### Silver

- Cleans and standardizes source data.
- Converts date and numeric fields into appropriate data types.
- Validates primary identifiers and required fields.
- Checks subscriber status, churn details, usage values, ticket status, and other applicable data-quality conditions.
- Separates valid and rejected records into individual Silver tables.
- Maintains validation reasons for rejected records.

### Gold

- `gold_churn_summary`: subscriber counts, churn rates, regions, plans, and churn reasons.
- `gold_usage_summary`: monthly data usage, voice usage, revenue, ARPU, and dropped calls.
- `gold_ticket_summary`: support-ticket counts, ticket statuses, categories, and resolution times.
- `gold_churn_drivers`: churn-rate analysis by ticket bands and network-quality bands.

## Data Quality Rules

| Rule | Treatment |
|------|-----------|
| Completeness | Missing required subscriber, plan, usage, and ticket identifiers are identified |
| Standardization | Source data is cleaned and standardized in the Silver layer |
| Type validity | Date and numeric fields are converted and validated |
| Business validity | Invalid usage, bill amounts, dates, statuses, and other business fields are identified |
| Duplicates | Duplicate plan, subscriber, usage, and ticket identifiers are detected |
| Churn consistency | Subscriber status and churn details are checked for consistency |
| Ticket validation | Ticket status, category, priority, and created date are validated |
| Auditability | Raw source data is preserved in Bronze, and rejected records are tracked separately |

Details: [`docs/data_quality_rules.md`](docs/data_quality_rules.md)

## Reconciliation

| Check | Expected Result |
|-------|----------------|
| Source CSV rows | 6,998 |
| Bronze rows | 6,998 |
| Silver rows (valid) | 6,794 |
| Silver rows (rejected) | 204 |
| Bronze = Silver valid + rejected | 6,998 |
| Gold total subscribers | 857 |
| Gold churned subscribers | 152 |
| Gold usage records | 4,693 |
| Gold total revenue | ₹2,695,923.73 |
| Gold total tickets | 1,239 |

**Key business metrics:**

- Total subscribers: 857 (705 active and 152 churned)
- Overall churn rate: 17.74%
- Total revenue: ₹2,695,923.73
- Average revenue per user (ARPU): ₹574.46
- Total data usage: 271,904.86 GB
- Total dropped calls: 12,155
- Total support tickets: 1,239

Queries and documentation: [`validation/`](validation/) and [`docs/reconciliation.md`](docs/reconciliation.md)

## How to Run

1. Upload the four CSV source files to a Unity Catalog Volume and confirm the required read permissions.
2. Clone this repository into your Databricks workspace using Git folders.
3. Navigate to **Jobs & Pipelines** and create a new **Lakeflow Spark Declarative Pipeline**.
4. Select **Python** as the pipeline language and configure the target catalog as `telecom` and schema as `default`.
5. Add the Python source file containing the Bronze, Silver, and Gold dataset definitions.
6. Configure triggered execution and start the pipeline.
7. Create a Databricks Workflow to execute the pipeline and run validation checks after successful completion.
8. Query the Gold tables and build the Databricks AI/BI Dashboard.

## Business Requirements Coverage

| ID | Requirement | Status |
|----|-------------|--------|
| BR-01 | Subscriber churn analysis | `gold_churn_summary` |
| BR-02 | Region and plan performance | `gold_churn_summary` |
| BR-03 | Churn reason analysis | `gold_churn_summary` |
| BR-04 | Usage and revenue analysis | `gold_usage_summary` |
| BR-05 | ARPU and dropped-call analysis | `gold_usage_summary` |
| BR-06 | Customer-support ticket analysis | `gold_ticket_summary` |
| BR-07 | Churn drivers and network-quality analysis | `gold_churn_drivers` |
| BR-08 | Data-quality tracking and reconciliation | Silver rejected tables and `validation/` |

## Key Learnings

- Understanding the Medallion Architecture and the purpose of Bronze, Silver, and Gold layers.
- Building automated ingestion and transformation pipelines using Lakeflow Spark Declarative Pipelines.
- Applying practical data-quality validation and separating valid and rejected records.
- Using Databricks Workflows for pipeline orchestration and validation.
- Transforming raw telecom data into meaningful business metrics and dashboard insights.

## Future Improvements

- Implement incremental processing for continuously arriving telecom datasets.
- Add automated alerts for data-quality failures and pipeline execution issues.
- Develop churn prediction models using machine-learning techniques.
- Integrate real-time network monitoring and additional telecom data sources.

## License

MIT (see `LICENSE`)
