{{ config(materialized='view', tags=['staging']) }}

select
    md5(member_id)           as member_key,
    enrollment_date::date    as enrollment_date,
    upper(line_of_business)  as line_of_business
from {{ source('raw', 'members') }}
