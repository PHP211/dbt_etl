{{ config(
    materialized='table'
) }}

select
    customer_id,
    customer_name,
    customer_category_id,
    buying_group_id,
    credit_limit,
    standard_discount_pct,
    payment_days,
    is_on_credit_hold,
    is_statement_sent,
    account_opened_date
from {{ ref('stg_sales_customers') }}
