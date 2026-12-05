from database import get_connection

try:
    with get_connection() as connection:
        with connection.cursor() as cur:
            cur.execute("SELECT version();")
            version = cur.fetchone()[0]
    print("Database connection successful!")
    print("PostgreSQL:", version)

except Exception as error:
    print("Database connection failed!")
    print("Error:", error)
