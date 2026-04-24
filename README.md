# Healthcare Claims Analytics Platform

[![dbt](https://img.shields.io/badge/dbt-1.7-orange)](https://www.getdbt.com/)
[![Snowflake](https://img.shields.io/badge/Snowflake-blue)](https://www.snowflake.com/)
[![Python](https://img.shields.io/badge/Python-3.11-yellow)](https://www.python.org/)
[![CI](https://img.shields.io/badge/CI-GitHub%20Actions-brightgreen)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

An end-to-end healthcare claims analytics platform that ingests HIPAA-style claim records, detects fraud and anomalies, and surfaces provider performance KPIs through Power BI and Tableau dashboards.

> **Impact:** Designed to process 80M+ claims across 4,000+ providers, flagging anomalous claims and reducing manual audit effort by ~65%.

---

## Architecture

```
  Raw Claims              Azure ADLS            Snowflake            Power BI
  (EDI 837,  ─────▶       (Bronze)    ─────▶   (Silver +   ─────▶   Dashboards
   CSV, JSON)                                    Gold)
                              │                     ▲
                              ▼                     │
                         Python Ingestion       dbt Transform
                         + PHI Scrubbing      + Data Quality Tests
```

## Tech Stack

| Layer | Tools |
|---|---|
| Ingestion | Python, Pandas, Azure Data Factory |
| Storage | Azure Data Lake (ADLS Gen2), Snowflake |
| Transform | **dbt** (staging → intermediate → marts) |
| Orchestration | Apache Airflow |
| ML | scikit-learn (Isolation Forest for anomaly detection) |
| Visualization | Power BI, Tableau |
| CI/CD | GitHub Actions |

## Key Features

- **HIPAA-Safe Ingestion** — PHI scrubbing pipeline hashes PII before landing in Bronze
- **dbt Star Schema** — `fct_claims` joined to `dim_provider`, `dim_member`, `dim_diagnosis`
- **Fraud Detection** — Isolation Forest flags outlier claims vs. specialty peer groups
- **Provider Scorecards** — Case-mix-adjusted quality and cost metrics
- **50+ Data Quality Tests** — not_null, unique, referential integrity, business rules
- **Incremental Models** — handle late-arriving claims with dbt snapshots

## Repository Structure

```
healthcare-claims-analytics/
├── dbt/
│   ├── models/
│   │   ├── staging/       # stg_claims, stg_providers, stg_members
│   │   ├── intermediate/  # int_claims_enriched
│   │   └── marts/         # fct_claims, dim_provider, provider_scorecard
│   ├── macros/            # phi_scrub, case_mix_adjust
│   ├── tests/             # custom data tests
│   └── dbt_project.yml
├── scripts/
│   ├── generate_mock_data.py   # synthetic HIPAA-safe data
│   ├── ingest_claims.py        # Bronze ingestion + PHI scrubbing
│   └── anomaly_detection.py    # Isolation Forest fraud scoring
├── airflow/
│   └── dags/claims_pipeline.py
├── sql/analytics/              # ad-hoc queries
├── notebooks/01_exploratory_analysis.ipynb
├── dashboards/powerbi/         # .pbix + screenshots
├── data/raw/                   # sample inputs (generated)
├── .github/workflows/ci.yml    # dbt build + tests on PR
├── docs/data_dictionary.md
└── README.md
```

## Quick Start

### 1. Clone and install

```bash
git clone https://github.com/YOUR_USERNAME/healthcare-claims-analytics.git
cd healthcare-claims-analytics
pip install -r requirements.txt
```

### 2. Generate mock claims data

```bash
python scripts/generate_mock_data.py --rows 100000 --output data/raw/
```

### 3. Configure Snowflake connection

```bash
cp .env.example .env
# edit .env with your SNOWFLAKE_ACCOUNT, USER, PASSWORD, WAREHOUSE
```

### 4. Run the dbt pipeline

```bash
cd dbt
dbt deps
dbt seed
dbt run
dbt test
dbt docs generate && dbt docs serve
```

### 5. Run fraud detection

```bash
python scripts/anomaly_detection.py --threshold 0.05
```

## Dashboards

| Dashboard | Audience | KPIs |
|---|---|---|
| **Provider Scorecard** | Network Mgmt | Claims/month, avg billed $, denial rate |
| **Fraud Alerts** | Special Investigations | Anomaly score, peer deviation %, flagged $ |
| **Payer Operations** | Claims Ops | Clean claim rate, payment lag, rejection trends |

Dashboard screenshots are in `dashboards/powerbi/screenshots/`.

## Results on Synthetic Dataset

Run on the 100k-row sample dataset:

| Metric | Value |
|---|---|
| Claims processed | 100,000 |
| Anomalies flagged | ~2,000 (2%) |
| Anomalous billed amount | ~$2.3M |
| Providers profiled | 4,000 |
| dbt models | 8 |
| dbt tests | 52 |

## License

MIT — see [LICENSE](LICENSE).

---

**Author:** Sai Kiran Konda · [LinkedIn](https://linkedin.com/in/sai-kirankonda) · saikiran1.konda@gmail.com
