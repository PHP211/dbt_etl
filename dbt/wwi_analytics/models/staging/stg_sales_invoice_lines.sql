{{ config(
    materialized='incremental',
    unique_key='invoice_line_id'
) }}


select
    invoicelineid  as invoice_line_id,
    invoiceid      as invoice_id,
    stockitemid    as stock_item_id,
    quantity       as quantity,
    unitprice      as unit_price,
    extendedprice  as extended_price,
    lineprofit     as line_profit,
    lasteditedwhen as last_edited_when
from {{ source('raw', 'wwi_sales_invoice_lines') }}


{% if is_incremental() %}
    where lasteditedwhen > (
        select max(last_edited_when) from {{ this }}
    )
{% endif %}
