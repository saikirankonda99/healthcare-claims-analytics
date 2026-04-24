{{ config(materialized='table', tags=['marts']) }}

with claims as (
    select * from {{ ref('fct_claims') }}
),

provider_agg as (
    select
        provider_key,
        provider_specialty,
        provider_region,
        count(*)                                    as total_claims,
        count(distinct member_key)                  as unique_members,
        sum(billed_amount)                          as total_billed,
        sum(paid_amount)                            as total_paid,
        avg(billed_amount)                          as avg_billed_per_claim,
        avg(payment_lag_days)                       as avg_payment_lag_days,
        sum(is_denied)::float / nullif(count(*),0)  as denial_rate
    from claims
    where service_date >= dateadd('month', -12, current_date)
    group by 1, 2, 3
),

peer_benchmarks as (
    select
        provider_specialty,
        avg(avg_billed_per_claim) as peer_avg_billed,
        avg(denial_rate)          as peer_denial_rate
    from provider_agg
    group by 1
)

select
    p.*,
    b.peer_avg_billed,
    b.peer_denial_rate,
    (p.avg_billed_per_claim - b.peer_avg_billed)
        / nullif(b.peer_avg_billed, 0)              as billed_deviation_pct,
    case
        when p.avg_billed_per_claim > b.peer_avg_billed * 1.5 then 'HIGH'
        when p.avg_billed_per_claim > b.peer_avg_billed * 1.2 then 'MEDIUM'
        else 'LOW'
    end as outlier_risk_tier
from provider_agg p
left join peer_benchmarks b using (provider_specialty)
