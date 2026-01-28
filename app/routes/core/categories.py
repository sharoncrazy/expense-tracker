from flask import Blueprint, jsonify, request
from flask_login import login_required
from app.db import get_db
from psycopg2 import Error

categories_bp = Blueprint('categories', __name__)

@categories_bp.route('/', methods=['GET'])
def list_categories():
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("SELECT id, name FROM categories ORDER BY name")
        rows = cur.fetchall()
        categories = [{'id': row[0], 'name': row[1]} for row in rows]
        return jsonify({'categories': categories})
    except Error as e:
        return jsonify({'error': str(e)}), 500
    finally:
        cur.close()

@categories_bp.route('/', methods=['POST'])
@login_required
def add_category():
    data = request.get_json()
    name = data.get('name')

    if not name:
        return jsonify({'error': 'Name is required'}), 400

    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO categories (name) VALUES (%s) RETURNING id",
            (name,)
        )
        new_id = cur.fetchone()[0]
        conn.commit()
        return jsonify({'message': 'Category added', 'id': new_id, 'name': name}), 201
    except Error as e:
        conn.rollback()
        if "unique" in str(e).lower():
            return jsonify({'error': f'Category "{name}" already exists'}), 409
        return jsonify({'error': 'Failed to add category'}), 500
    finally:
        cur.close()