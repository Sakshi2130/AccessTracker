import psycopg2


def get_connection():

    return psycopg2.connect(
        host="localhost",
        database="accesstracker",
        user="postgres",
        password="12345678"
    )