# app/models/user.py
from werkzeug.security import generate_password_hash, check_password_hash
from app.db import get_db
from psycopg2 import Error

class User:
    

    def __init__(self, id, username, email):
        self.id = id
        self.username = username
        self.email = email

        
        self.is_authenticated = True
        self.is_active = True
        self.is_anonymous = False

    def get_id(self):
        """Flask-Login requires this method — returns user ID as string"""
        return str(self.id)

    @staticmethod
    def create(username, email, password):
        """
        Create a new user in the database.
        Returns the new user ID if successful.
        """
        password_hash = generate_password_hash(password)
        conn = get_db()
        cur = conn.cursor()
        try:
            cur.execute(
                """
                INSERT INTO users (username, email, password_hash)
                VALUES (%s, %s, %s)
                RETURNING id
                """,
                (username, email, password_hash)
            )
            user_id = cur.fetchone()[0]
            conn.commit()
            return user_id
        except Error as e:
            conn.rollback()
            if "unique" in str(e).lower():
                raise ValueError("Username or email already exists")
            raise e
        finally:
            cur.close()

    @staticmethod
    def get_by_email(email):
        """
        Find user by email (used during login).
        Returns dict with id, username, password_hash if found, else None.
        """
        conn = get_db()
        cur = conn.cursor()
        try:
            cur.execute(
                "SELECT id, username, password_hash FROM users WHERE email = %s",
                (email,)
            )
            row = cur.fetchone()
            if row:
                return {
                    'id': row[0],
                    'username': row[1],
                    'password_hash': row[2]
                }
            return None
        finally:
            cur.close()

    @staticmethod
    def get_by_id(user_id):
        """
        Find user by ID (used by Flask-Login user_loader).
        Returns User object if found, else None.
        """
        conn = get_db()
        cur = conn.cursor()
        try:
            cur.execute(
                "SELECT id, username, email FROM users WHERE id = %s",
                (user_id,)
            )
            row = cur.fetchone()
            if row:
                return User(row[0], row[1], row[2])
            return None
        finally:
            cur.close()

    @staticmethod
    def verify_password(stored_hash, password):
        """Check if password matches the stored hash"""
        return check_password_hash(stored_hash, password)