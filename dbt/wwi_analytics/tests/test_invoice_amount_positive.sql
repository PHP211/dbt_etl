select *
from {{ ref('stg_sales_invoice_lines') }}
where extended_price < 0
