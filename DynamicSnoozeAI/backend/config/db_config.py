import mysql.connector

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",   # set your MySQL password
        database="dynamic_snooze_ai"
    )
