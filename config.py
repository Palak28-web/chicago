# import mysql.connector

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Akki@1823",
    "database": "chicago_crime_db"
}

# def test_mysql_connection():
#     try:
#         conn = mysql.connector.connect(**DB_CONFIG)
#         if conn.is_connected():
#             print("✅ Connected to MySQL successfully")
#         conn.close()
#     except Exception as e:
#         print("❌ MySQL connection failed:", e)

# test_mysql_connection()