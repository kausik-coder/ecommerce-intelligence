import mysql.connector
from sqlalchemy import create_engine

def get_connection():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="#a1B2c3D4",
        database="ecommerce_db"
    )
    return conn

def get_engine():
    engine = create_engine(
        "mysql+mysqlconnector://root:%23a1B2c3D4@localhost/ecommerce_db"
    )
    return engine