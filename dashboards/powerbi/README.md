# Power BI Dashboards

This folder contains the `.pbix` source files for the three production dashboards.

## Files (add your own after publishing)

- `provider_scorecard.pbix` — Provider performance vs. peers
- `fraud_alerts.pbix` — Anomaly-flagged claims dashboard
- `payer_ops.pbix` — Claims operations metrics

## Data Source

Dashboards connect directly to the Snowflake `ANALYTICS` schema:
- `analytics.fct_claims`
- `analytics.provider_scorecard`
- `analytics.dim_provider`

## Refresh Schedule

Datasets refresh nightly at 4:00 AM ET via Power BI Service, triggered by the
`refresh_powerbi_datasets` task in the Airflow DAG.
