{{ config(materialized='table', tags=['marts', 'dim']) }}

select * from {{ ref('stg_providers') }}
