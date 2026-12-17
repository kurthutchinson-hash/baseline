import os, psycopg
def connect():
    return psycopg.connect(host='db',dbname='baseline',user='postgres',password=os.environ['DB_PASSWORD'],connect_timeout=4)
