-- Top 25 providers with largest positive deviation from specialty peers
select
    provider_key,
    provider_specialty,
    total_claims,
    avg_billed_per_claim,
    peer_avg_billed,
    round(billed_deviation_pct * 100, 1) as billed_deviation_pct,
    outlier_risk_tier
from analytics.provider_scorecard
where outlier_risk_tier in ('HIGH', 'MEDIUM')
order by billed_deviation_pct desc
limit 25;
