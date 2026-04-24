# Data Dictionary

## fct_claims

| Column | Type | Description |
|---|---|---|
| claim_id | varchar | Unique claim identifier |
| member_key | varchar(32) | MD5 hash of member_id (PHI-safe) |
| provider_key | varchar(32) | MD5 hash of provider_id (PHI-safe) |
| service_date | date | Date service was rendered |
| submission_date | date | Date claim was submitted to payer |
| paid_date | date | Date claim was paid |
| submission_lag_days | int | service_date → submission_date |
| payment_lag_days | int | submission_date → paid_date |
| diagnosis_code | varchar | ICD-10 diagnosis code |
| procedure_code | varchar | CPT procedure code |
| billed_amount | decimal | Amount billed by provider |
| allowed_amount | decimal | Amount allowed by payer |
| paid_amount | decimal | Actual amount paid |
| disallowed_amount | decimal | billed - allowed |
| is_denied | int | 1 if claim_status = DENIED |
| claim_status | varchar | PAID / DENIED / PENDING / ADJUSTED |
| line_of_business | varchar | COMMERCIAL / MEDICARE / MEDICAID |

## provider_scorecard

| Column | Description |
|---|---|
| total_claims | Count over trailing 12 months |
| unique_members | Distinct members served |
| avg_billed_per_claim | Mean billed $ |
| denial_rate | % claims denied |
| peer_avg_billed | Specialty mean |
| billed_deviation_pct | (provider - peer) / peer |
| outlier_risk_tier | HIGH / MEDIUM / LOW |
