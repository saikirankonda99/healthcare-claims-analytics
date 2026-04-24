{{ config(materialized='view', tags=['staging', 'claims']) }}

with source as (
    select * from {{ source('raw', 'claims') }}
),

cleaned as (
    select
        claim_id,
        md5(member_id)                             as member_key,
        md5(provider_id)                           as provider_key,
        service_date::date                         as service_date,
        submission_date::date                      as submission_date,
        paid_date::date                            as paid_date,
        diagnosis_code,
        procedure_code,
        place_of_service,
        coalesce(billed_amount, 0)::decimal(12,2)  as billed_amount,
        coalesce(allowed_amount, 0)::decimal(12,2) as allowed_amount,
        coalesce(paid_amount, 0)::decimal(12,2)    as paid_amount,
        claim_status,
        upper(line_of_business)                    as line_of_business,
        current_timestamp                          as _loaded_at
    from source
    where claim_id is not null
      and service_date >= '{{ var("start_date") }}'
)

select * from cleaned
