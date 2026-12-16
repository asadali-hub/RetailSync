
import os
import sys
from datetime import datetime

import psycopg2
from decimal import Decimal
from psycopg2.extras import RealDictCursor
from pymongo import MongoClient, UpdateOne
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
MONGODB_URI = os.getenv("MONGODB_URI")

DATABASE_NAME = "retailsync_analytics"


def get_postgres_data(query):
    connection = psycopg2.connect(
        DATABASE_URL,
        connect_timeout=5
    )

    try:
        with connection.cursor(
            cursor_factory=RealDictCursor
        ) as cursor:
            cursor.execute(query)
            return [dict(row) for row in cursor.fetchall()]
    finally:
        connection.close()



def sync_collection(collection, documents, key):
    if not documents:
        print(f"No records found for {collection.name}")
        return 0

    operations = []

    for document in documents:

        # Convert PostgreSQL Decimal values to MongoDB-compatible floats
        clean_document = {
            field: float(value) if isinstance(value, Decimal) else value
            for field, value in document.items()
        }

        document_id = clean_document[key]

        operations.append(
            UpdateOne(
                {"_id": document_id},
                {"$set": clean_document},
                upsert=True
            )
        )

    result = collection.bulk_write(
        operations,
        ordered=False
    )

    return result.upserted_count + result.modified_count



def main():
    if not DATABASE_URL or not MONGODB_URI:
        raise ValueError(
            "DATABASE_URL or MONGODB_URI missing in .env"
        )

    print("Connecting to PostgreSQL...")
    
    # Product analytics from inventory and order_items
    product_query = """
        SELECT
            i.product_id,
            i.product_name,
            i.quantity_available,
            i.warehouse_location,
            COALESCE(SUM(oi.quantity), 0) AS units_sold,
            COALESCE(
                SUM(oi.quantity * oi.unit_price), 0
            ) AS sales_revenue
        FROM inventory i
        LEFT JOIN order_items oi
            ON i.product_id = oi.product_id
        GROUP BY
            i.product_id,
            i.product_name,
            i.quantity_available,
            i.warehouse_location
        ORDER BY i.product_id;
    """

    # Customer analytics from actual order history
    customer_query = """
        SELECT
            customer_id,
            COUNT(*) AS total_orders,
            COALESCE(SUM(total_amount), 0) AS total_spent,
            ROUND(AVG(total_amount), 2) AS average_order_value,
            MAX(created_at) AS last_order_date
        FROM orders
        GROUP BY customer_id
        ORDER BY customer_id;
    """

    products = get_postgres_data(product_query)
    customers = get_postgres_data(customer_query)

    print(f"Products fetched: {len(products)}")
    print(f"Customers fetched: {len(customers)}")

    print("Connecting to MongoDB...")

    client = MongoClient(
        MONGODB_URI,
        serverSelectionTimeoutMS=5000
    )

    try:
        client.admin.command("ping")

        database = client[DATABASE_NAME]

        product_collection = database["product_analytics"]
        customer_collection = database["customer_activity"]

        product_count = sync_collection(
            product_collection,
            products,
            "product_id"
        )

        customer_count = sync_collection(
            customer_collection,
            customers,
            "customer_id"
        )

        database["sync_metadata"].update_one(
            {"_id": "postgres_sync"},
            {
                "$set": {
                    "status": "success",
                    "last_sync": datetime.now().isoformat(),
                    "products_synced": len(products),
                    "customers_synced": len(customers)
                }
            },
            upsert=True
        )

        print("\nSYNC COMPLETED SUCCESSFULLY")
        print(f"Product records inserted/updated: {product_count}")
        print(f"Customer records inserted/updated: {customer_count}")
        print(f"MongoDB database: {DATABASE_NAME}")

    finally:
        client.close()


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"\nSYNC FAILED: {error}")
        sys.exit(1)
