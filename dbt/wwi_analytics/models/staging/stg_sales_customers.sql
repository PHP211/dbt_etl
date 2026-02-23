{{ config(
    materialized='incremental',
    unique_key='customer_id'
) }}

select
    customerid                 as customer_id,
    customername               as customer_name,
    customercategoryid         as customer_category_id,
    buyinggroupid              as buying_group_id,
    creditlimit                as credit_limit,
    standarddiscountpercentage as standard_discount_pct,
    paymentdays                as payment_days,
    isoncredithold             as is_on_credit_hold,
    isstatementsent            as is_statement_sent,
    accountopeneddate          as account_opened_date
from {{ source('raw', 'wwi_sales_customers') }}

{% if is_incremental() %}
    where accountopeneddate > (
        select max(account_opened_date) from {{ this }}
    )
{% endif %}