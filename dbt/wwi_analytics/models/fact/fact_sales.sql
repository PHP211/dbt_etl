{{ config(
    materialized='incremental',
    unique_key='invoice_line_id',
    incremental_strategy='merge'
) }}

select
    il.invoice_line_id,
    i.invoice_id,
    i.invoice_date,
    i.customer_id,
    il.stock_item_id,
    il.quantity,
    il.unit_price,
    il.extended_price,
    il.line_profit,
    il.last_edited_when
from {{ ref('stg_sales_invoice_lines') }} il
join {{ ref('stg_sales_invoices') }} i
  on il.invoice_id = i.invoice_id


{% if is_incremental() %}
where il.last_edited_when > (
    select max(last_edited_when) from {{ this }}
)
{% endif %}
