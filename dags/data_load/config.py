import os
from dotenv import load_dotenv
from urllib.parse import quote_plus

load_dotenv()

from urllib.parse import quote_plus
import os

SQLSERVER_CONN = (
    "mssql+pyodbc://"
    f"{os.getenv('SQLSERVER_USER')}:"
    f"{quote_plus(os.getenv('SQLSERVER_PASSWORD'))}"
    f"@{os.getenv('SQLSERVER_HOST')}:"
    f"{os.getenv('SQLSERVER_PORT')}/"
    f"{os.getenv('SQLSERVER_DB')}"
    "?driver=" + quote_plus(os.getenv("SQLSERVER_DRIVER")) +
    "&Encrypt=no"
    "&TrustServerCertificate=yes"
    "&Connection Timeout=30"
)


SNOWFLAKE_CONFIG = {
    "user": os.getenv("SF_USER"),
    "password": os.getenv("SF_PASSWORD"),
    "account": os.getenv("SF_ACCOUNT"),
    "warehouse": os.getenv("SF_WAREHOUSE"),
    "database": os.getenv("SF_DATABASE"),
    "schema": os.getenv("SF_SCHEMA"),
    "role": os.getenv("SF_ROLE"),
}

WWI_TABLE_CONFIG = {
    "Sales.Customers": {
        "source_schema": "Sales",
        "source_table": "Customers",
        "target_table": "wwi_sales_customers",
        "incremental": {
            "strategy": "append_id",
            "column": "CustomerID"
        },
        "columns": {
            "customerid",
            "customername",
            "customercategoryid",
            "buyinggroupid",
            "billtocustomerid",
            "deliverycityid",
            "postalcityid",
            "creditlimit",
            "standarddiscountpercentage",
            "paymentdays",
            "isoncredithold",
            "isstatementsent",
            "accountopeneddate",
            "phonenumber",
            "websiteurl",
        }
    },
    "Sales.Invoices": {
        "source_schema": "Sales",
        "source_table": "Invoices",
        "target_table": "wwi_sales_invoices",
        "incremental": {
            "strategy": "timestamp",
            "column": "LastEditedWhen"
        },
        "columns": {
            "invoiceid",
            "invoicedate",
            "customerid",
            "orderid",
            "salespersonpersonid",
            "iscreditnote",
            "totaldryitems",
            "totalchilleritems",
            "lasteditedwhen"
        }
    },
    "Sales.InvoiceLines": {
        "source_schema": "Sales",
        "source_table": "InvoiceLines",
        "target_table": "wwi_sales_invoice_lines",
        "incremental": {
            "strategy": "timestamp",
            "column": "LastEditedWhen"
        },
        "columns": {
            "invoicelineid",
            "invoiceid",
            "stockitemid",
            "quantity",
            "unitprice",
            "extendedprice",
            "lineprofit",
            "lasteditedwhen"
        }
    },
    "Warehouse.StockItems": {
        "source_schema": "Warehouse",
        "source_table": "StockItems",
        "target_table": "wwi_warehouse_stock_items",
        "incremental": {
            "strategy": "append_id",
            "column": "StockItemID"
        },
        "columns": {
            "stockitemid",
            "stockitemname",
            "brand",
            "size",
            "ischillerstock",
            "unitprice"
        }
    },
}
