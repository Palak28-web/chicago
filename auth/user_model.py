import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
from modules.usecase4_mysql import get_mysql_connection

def get_user_by_username(username):
    conn = get_mysql_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE name = %s", (username,))
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    return user


def create_user(username, password):
    password_hash = generate_password_hash(password)
    conn = get_mysql_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (name, password_hash) VALUES (%s, %s)",
            (username, password_hash)
        )
        conn.commit()
        return True
    except mysql.connector.IntegrityError:
        return False
    finally:
        cursor.close()
        conn.close()


def verify_password(stored_hash, password):
    return check_password_hash(stored_hash, password)
