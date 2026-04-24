{{ config(
    materialized='incremental',
    unique_key='claim_id',
    tags=['marts', 'fact']
) }}

with claims as (
    select * from {{ ref('stg_claims') }}
    {% if is_incremental() %}
      where _loaded_at > (select max(_loaded_at) from {{ this }})
    {% endif %}
),

provider as (
    select * from {{ ref('dim_provider') }}
),

enriched as (
    select
        c.claim_id,
        c.member_key,
        c.provider_key,
        p.provider_specialty,
        p.provider_region,
        c.service_date,
        c.submission_date,
        c.paid_date,
        datediff('day', c.service_date, c.submission_date) as submission_lag_days,
        datediff('day', c.submission_date, c.paid_date)    as payment_lag_days,
        c.diagnosis_code,
        c.procedure_code,
        c.billed_amount,
        c.allowed_amount,
        c.paid_amount,
        (c.billed_amount - c.allowed_amount)               as disallowed_amount,
        case when c.claim_status = 'DENIED' then 1 else 0 end as is_denied,
        c.claim_status,
        c.line_of_business,
        c._loaded_at
    from claims c
    left join provider p on c.provider_key = p.provider_key
)

select * from enriched
