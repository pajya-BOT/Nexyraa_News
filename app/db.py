import psycopg2
from psycopg2.pool import SimpleConnectionPool
from app.config import DATABASE_URL

pool = SimpleConnectionPool(
    1,
    10,
    DATABASE_URL
)

def get_connection():
    return pool.getconn()

def release_connection(conn):
    pool.putconn(conn)
