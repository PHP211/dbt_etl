{{ config(
    materialized='incremental',
    unique_key='invoice_id'
) }}

select
    invoiceid         as invoice_id,
    invoicedate       as invoice_date,
    customerid        as customer_id,
    iscreditnote      as is_credit_note,
    totaldryitems     as total_dry_items,
    totalchilleritems as total_chiller_items,
    lasteditedwhen    as last_edited_when
from {{ source('raw', 'wwi_sales_invoices') }}


{% if is_incremental() %}
    where lasteditedwhen > (
        select max(last_edited_when) from {{ this }}
    )
{% endif %}