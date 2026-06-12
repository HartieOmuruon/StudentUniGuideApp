import mysql.connector

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="kenyan_universities",
        charset="utf8",
        collation="utf8_general_ci"
    )