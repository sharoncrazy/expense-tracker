# app/routes/core/expenses.py
from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user
from app.db import get_db
from datetime import datetime

expenses_bp = Blueprint('expenses', __name__)

@expenses_bp.route('/', methods=['POST'])
@login_required
def add_expense():
    data = request.get_json()
    
    category_id = data.get('category_id')
    amount = data.get('amount')
    description = data.get('description')
    date_str = data.get('date')  

    if not all([category_id, amount]):
        return jsonify({'error': 'category_id and amount are required'}), 400

    
    try:
        expense_date = datetime.strptime(date_str, '%Y-%m-%d').date() if date_str else datetime.now().date()
    except:
        expense_date = datetime.now().date()

    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute(
            """
            INSERT INTO expenses (user_id, category_id, amount, description, date)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING id
            """,
            (current_user.id, category_id, float(amount), description, expense_date)
        )
        new_id = cur.fetchone()[0]
        conn.commit()
        return jsonify({'message': 'Expense added', 'id': new_id}), 201
    except Exception as e:
        conn.rollback()
        return jsonify({'error': str(e)}), 400
    finally:
        cur.close()

@expenses_bp.route('/', methods=['GET'])
@login_required
def list_expenses():
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT e.id, e.amount, e.description, e.date, c.name as category_name
            FROM expenses e
            JOIN categories c ON e.category_id = c.id
            WHERE e.user_id = %s
            ORDER BY e.date DESC
        """, (current_user.id,))
        
        rows = cur.fetchall()
        expenses = [{
            'id': row[0],
            'amount': float(row[1]),
            'description': row[2],
            'date': str(row[3]),
            'category': row[4]
        } for row in rows]
        
        return jsonify({'expenses': expenses})
    except Error as e:
        return jsonify({'error': str(e)}), 500
    finally:
        cur.close()



@expenses_bp.route('/<int:expense_id>', methods=['DELETE'])
@login_required
def delete_expense(expense_id):
    conn = get_db()
    cur = conn.cursor()
    try:
        
        cur.execute(
            "SELECT id FROM expenses WHERE id = %s AND user_id = %s",
            (expense_id, current_user.id)
        )
        if not cur.fetchone():
            return jsonify({'error': 'Expense not found or not yours'}), 404

        
        cur.execute("DELETE FROM expenses WHERE id = %s", (expense_id,))
        conn.commit()
        return jsonify({'message': 'Expense deleted successfully'})
    except Error as e:
        conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        cur.close()