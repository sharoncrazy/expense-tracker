# app/routes/auth/routes.py
from flask import Blueprint, jsonify, request, session
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, logout_user, login_required
from app.db import get_db
from app.models.user import User

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')

    if not all([username, email, password]):
        return jsonify({'error': 'Missing fields'}), 400

    password_hash = generate_password_hash(password)
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO users (username, email, password_hash) VALUES (%s, %s, %s) RETURNING id",
            (username, email, password_hash)
        )
        user_id = cur.fetchone()[0]
        conn.commit()
        return jsonify({'message': 'Registered', 'user_id': user_id}), 201
    except Exception as e:
        conn.rollback()
        return jsonify({'error': 'Username or email exists'}), 409
    finally:
        cur.close()

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')

    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute(
            "SELECT id, username, password_hash FROM users WHERE email = %s",
            (email,)
        )
        row = cur.fetchone()
        if row and check_password_hash(row[2], password):
            user = type('User', (), {
                'id': row[0],
                'username': row[1],
                'is_authenticated': True,
                'is_active': True,
                'is_anonymous': False,
                'get_id': lambda: str(row[0])
            })
            login_user(user)
            session['user_id'] = row[0]  # also save in session as backup
            return jsonify({'message': 'Logged in', 'user_id': row[0]})
        return jsonify({'error': 'Wrong credentials'}), 401
    finally:
        cur.close()

@auth_bp.route('/me', methods=['GET'])
@login_required
def me():
    return jsonify({
        'id': current_user.id,
        'username': current_user.username
    })

@auth_bp.route('/logout', methods=['POST'])
@login_required
def logout():
    logout_user()
    session.pop('user_id', None)
    return jsonify({'message': 'Logged out'})