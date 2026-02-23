{{ config(
    materialized='incremental',
    unique_key='stock_item_id'
) }}


select
    stockitemid    as stock_item_id,
    stockitemname  as stock_item_name,
    brand          as brand,
    size           as size,
    ischillerstock as is_chiller_stock,
    unitprice      as unit_price
from {{ source('raw', 'wwi_warehouse_stock_items') }}


{% if is_incremental() %}
    where stockitemid > (
        select max(stock_item_id) from {{ this }}
    )
{% endif %}

