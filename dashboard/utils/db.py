
import os
import psycopg2
import pandas as pd
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()


# ==========================================
# POSTGRESQL CONNECTION
# ==========================================

def get_connection():
    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise ValueError("DATABASE_URL missing in .env file")

    return psycopg2.connect(
        database_url,
        connect_timeout=5
    )


def test_connection():
    conn = get_connection()

    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT current_database(), current_user, version();
            """)
            return cursor.fetchone()
    finally:
        conn.close()


def fetch_data(query, params=None):
    conn = get_connection()

    try:
        with conn.cursor() as cursor:
            cursor.execute(query, params)
            rows = cursor.fetchall()
            columns = [desc[0] for desc in cursor.description]

        return pd.DataFrame(rows, columns=columns)

    finally:
        conn.close()

# ==========================================
# POSTGRESQL ACID TRANSACTION TEST
# ==========================================

def run_acid_test():
    conn = get_connection()
    results = []

    try:
        conn.autocommit = False

        with conn.cursor() as cursor:

            # ATOMICITY TEST
            cursor.execute("""
                CREATE TEMP TABLE acid_test (
                    id INTEGER PRIMARY KEY,
                    amount INTEGER CHECK (amount > 0)
                ) ON COMMIT PRESERVE ROWS;
            """)
            conn.commit()

            try:
                cursor.execute(
                    "INSERT INTO acid_test VALUES (%s, %s);",
                    (1, 100)
                )
                cursor.execute(
                    "INSERT INTO acid_test VALUES (%s, %s);",
                    (2, -50)
                )
                conn.commit()
                results.append(("Atomicity", "FAILED"))
            except psycopg2.Error:
                conn.rollback()
                cursor.execute("SELECT COUNT(*) FROM acid_test;")
                count = cursor.fetchone()[0]

                results.append((
                    "Atomicity",
                    "PASSED" if count == 0 else "FAILED"
                ))

            # CONSISTENCY TEST
            try:
                cursor.execute(
                    "INSERT INTO acid_test VALUES (%s, %s);",
                    (3, -10)
                )
                conn.commit()
                results.append(("Consistency", "FAILED"))
            except psycopg2.Error:
                conn.rollback()
                results.append(("Consistency", "PASSED"))

            # ISOLATION TEST
            cursor.execute("SHOW transaction_isolation;")
            isolation = cursor.fetchone()[0]

            results.append((
                "Isolation Level Check",
                "PASSED" if isolation == "read committed" else isolation.upper()
            ))

            # DURABILITY TEST
            cursor.execute(
                "INSERT INTO acid_test VALUES (%s, %s);",
                (4, 200)
            )
            conn.commit()

            cursor.execute(
                "SELECT amount FROM acid_test WHERE id = 4;"
            )
            value = cursor.fetchone()[0]

            results.append((
                "Commit Read-back Check",
                "PASSED" if value == 200 else "FAILED"
            ))
    finally:
        conn.rollback()
        conn.close()

    return results

# ==========================================
# MONGODB SHARDED CLUSTER CONNECTION
# ==========================================

def get_sharded_mongo_connection():
    mongo_uri = os.getenv(
        "MONGOS_URI",
        "mongodb://127.0.0.1:27021"
    )

    client = MongoClient(
        mongo_uri,
        serverSelectionTimeoutMS=5000
    )

    # Verify that mongos is reachable
    client.admin.command("ping")

    return client
