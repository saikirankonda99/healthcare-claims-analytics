{{ config(materialized='view', tags=['staging']) }}

select
    md5(provider_id)         as provider_key,
    provider_specialty,
    provider_region,
    provider_type,
    credentialing_date::date as credentialing_date,
    is_active
from {{ source('raw', 'providers') }}
