
import psycopg2
from psycopg2 import Error
from flask import current_app, g
from app.config import Config

def get_db():
    if 'db' not in g:
        try:
            g.db = psycopg2.connect(**current_app.config['DB_CONFIG'])
            g.db.autocommit = False  
            print("Database connection opened") 
        except Error as e:
            print(f"DB connection failed: {e}")
            raise
    return g.db

def close_db(e=None):
    db = g.pop('db', None)
    if db is not None:
        try:
            if e is None:
                db.commit()
            else:
                db.rollback()
        except Error as err:
            print(f"Commit/rollback error: {err}")
        finally:
            db.close()
            print("Database connection closed")  # for debugging