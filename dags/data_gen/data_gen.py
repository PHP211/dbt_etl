import random
from faker import Faker
from datetime import datetime, date, timedelta
from sqlalchemy import text
from data_load.connections import create_sqlserver_engine
from data_load.config import SQLSERVER_CONN

SALES_SCHEMA = "Sales"
WAREHOUSE_SCHEMA = "Warehouse"

sql_engine = create_sqlserver_engine(SQLSERVER_CONN)
fake = Faker()

def trim(value, length):
    if value is None:
        return None
    return str(value).replace("\n", " ")[:length]

# ==============================
# INSERT CUSTOMERS
# ==============================

tomorrow = date.today() + timedelta(days=1)

def insert_customers(conn, n=3):
    inserted_ids = []

    for _ in range(n):
        result = conn.execute(text(f"""
            INSERT INTO [{SALES_SCHEMA}].[Customers] (
                CustomerName, BillToCustomerID,
                CustomerCategoryID, BuyingGroupID,
                PrimaryContactPersonID, AlternateContactPersonID,
                DeliveryMethodID, DeliveryCityID, PostalCityID,
                CreditLimit, AccountOpenedDate,
                StandardDiscountPercentage,
                IsStatementSent, IsOnCreditHold,
                PaymentDays, PhoneNumber, FaxNumber,
                DeliveryRun, RunPosition,
                WebsiteURL,
                DeliveryAddressLine1, DeliveryPostalCode,
                PostalAddressLine1, PostalPostalCode,
                LastEditedBy
            )
            OUTPUT INSERTED.CustomerID
            VALUES (
                :CustomerName, 1,
                1, 1,
                1, 1,
                1, 1, 1,
                :CreditLimit, :AccountOpenedDate,
                :Discount,
                1, 0,
                30, :Phone, :Fax,
                'RUN1', 'POS1',
                :Website,
                :DeliveryAddress, :DeliveryPostalCode,
                :PostalAddress, :PostalPostalCode,
                1
            )
        """), {
                "CustomerName": trim(fake.company(), 100),
                "CreditLimit": random.randint(1000, 10000),
                "AccountOpenedDate": tomorrow,
                "Discount": random.randint(0, 10),
                "Phone": trim(fake.phone_number(), 20),
                "Fax": trim(fake.phone_number(), 20),
                "Website": trim(fake.url(), 256),
                "DeliveryAddress": trim(fake.street_address(), 60),
                "DeliveryPostalCode": trim(fake.postcode(), 10),
                "PostalAddress": trim(fake.street_address(), 60),
                "PostalPostalCode": trim(fake.postcode(), 10),
            })

        new_id = result.scalar()
        inserted_ids.append(new_id)

    print(f"Inserted {n} customers")
    return inserted_ids


# ==============================
# INSERT STOCK ITEMS
# ==============================

def insert_stock_items(conn, n=5):
    inserted_ids = []

    for _ in range(n):
        result = conn.execute(text("""
            MERGE Warehouse.StockItems AS target
            USING (
                SELECT
                    :StockItemName AS StockItemName,
                    :IsChiller AS IsChillerStock,
                    :UnitPrice AS UnitPrice,
                    :RRP AS RecommendedRetailPrice
            ) AS source
            ON target.StockItemName = source.StockItemName

            WHEN MATCHED THEN
                UPDATE SET
                    UnitPrice = source.UnitPrice,
                    RecommendedRetailPrice = source.RecommendedRetailPrice,
                    IsChillerStock = source.IsChillerStock,
                    LastEditedBy = 1

            WHEN NOT MATCHED THEN
                INSERT (
                    StockItemName, SupplierID,
                    ColorID, UnitPackageID, OuterPackageID,
                    Brand, Size, LeadTimeDays,
                    QuantityPerOuter, IsChillerStock,
                    TaxRate, UnitPrice,
                    RecommendedRetailPrice,
                    TypicalWeightPerUnit,
                    LastEditedBy
                )
                VALUES (
                    source.StockItemName, 1,
                    1, 1, 1,
                    'BrandX', 'Medium', 5,
                    10, source.IsChillerStock,
                    10.0, source.UnitPrice,
                    source.RecommendedRetailPrice,
                    1.0,
                    1
                )
            OUTPUT inserted.StockItemID;
            """), {
                "StockItemName": fake.word().capitalize(),
                "IsChiller": random.randint(0, 1),
                "UnitPrice": random.uniform(5, 50),
                "RRP": random.uniform(50, 100),
        })

        inserted_ids.append(result.scalar())

    print(f"Inserted {n} stock items")
    return inserted_ids


# ==============================
# INSERT INVOICES + LINES
# ==============================

def insert_invoices(conn, customer_ids, stock_ids, n=5):
    for _ in range(n):
        customer_id = random.choice(customer_ids)

        result = conn.execute(text(f"""
            INSERT INTO [{SALES_SCHEMA}].[Invoices] (
                CustomerID, BillToCustomerID,
                OrderID, DeliveryMethodID,
                ContactPersonID, AccountsPersonID,
                SalespersonPersonID, PackedByPersonID,
                InvoiceDate,
                IsCreditNote,
                TotalDryItems, TotalChillerItems,
                LastEditedBy, LastEditedWhen
            )
            OUTPUT INSERTED.InvoiceID
            VALUES (
                :CustomerID, :CustomerID,
                :OrderID, 1,
                1, 1, 1, 1,
                :InvoiceDate,
                0,
                0, 0,
                1, :LastEditedWhen
            )
        """), {
            "CustomerID": customer_id,
            "OrderID": random.randint(1, 10000),
            "InvoiceDate": tomorrow,
            "LastEditedWhen": datetime.now() + timedelta(days=1)
        })

        invoice_id = result.scalar()

        # Insert invoice lines
        for _ in range(random.randint(1, 4)):
            stock_id = random.choice(stock_ids)
            quantity = random.randint(1, 10)
            unit_price = random.uniform(10, 100)
            tax_rate = 10
            extended_price = quantity * unit_price
            tax_amount = extended_price * tax_rate / 100

            conn.execute(text(f"""
                INSERT INTO [{SALES_SCHEMA}].[InvoiceLines] (
                    InvoiceID,
                    StockItemID, Description,
                    PackageTypeID, Quantity,
                    UnitPrice, TaxRate,
                    TaxAmount, LineProfit,
                    ExtendedPrice,
                    LastEditedBy, LastEditedWhen
                )
                VALUES (
                    :InvoiceID,
                    :StockItemID, :Description,
                    1, :Quantity,
                    :UnitPrice, :TaxRate,
                    :TaxAmount, :LineProfit,
                    :ExtendedPrice,
                    1, :LastEditedWhen
                )
            """), {
                "InvoiceID": invoice_id,
                "StockItemID": stock_id,
                "Description": fake.word(),
                "Quantity": quantity,
                "UnitPrice": unit_price,
                "TaxRate": tax_rate,
                "TaxAmount": tax_amount,
                "LineProfit": extended_price * 0.2,
                "ExtendedPrice": extended_price,
                "LastEditedWhen": datetime.now() + timedelta(days=1)
            })

    print(f"Inserted {n} invoices with lines")


# ==============================
# RUN
# ==============================

def generate_data(engine):
    with engine.begin() as conn:
        customers = insert_customers(conn, 3)
        stock_items = insert_stock_items(conn, 5)
        insert_invoices(conn, customers, stock_items, 5)

    print("✅ Data generation completed successfully!")
