# db.py — Database Connection Module
import mysql.connector
from mysql.connector import Error

DB_CONFIG = {
    "host":     "localhost",
    "user":     "root",
    "password": "password@123",   
    "database": "ride_fleet_db",
    "autocommit": False,
    "connect_timeout": 30 
}

def get_connection():
    """Return a new MySQL connection."""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        # Set session timeout
        cursor = conn.cursor()
        cursor.execute("SET SESSION wait_timeout = 60")
        cursor.execute("SET SESSION interactive_timeout = 60")
        cursor.close()
        return conn
    except Error as e:
        print(f"[DB ERROR] Could not connect: {e}")
        raise

def execute_query(sql, params=None, fetch=False):
    """
    Run a single SQL statement.
    fetch=True  → returns list of dicts
    fetch=False → commits and returns lastrowid
    """
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(sql, params or ())
        if fetch:
            result = cursor.fetchall()
            return result
        else:
            conn.commit()
            return cursor.lastrowid
    except Error as e:
        if conn:
            conn.rollback()
        raise e
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

def call_procedure(proc_name, args=()):
    """Call a stored procedure and return result sets."""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.callproc(proc_name, args)
        results = []
        for result in cursor.stored_results():
            results.extend(result.fetchall())
        conn.commit()
        return results
    except Error as e:
        if conn:
            conn.rollback()
        raise e
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()