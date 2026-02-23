{{ config(
    materialized='table'
) }}

select
    stock_item_id,
    stock_item_name,
    brand,
    size,
    is_chiller_stock,
    unit_price
from {{ ref('stg_warehouse_stock_items') }}
