
from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user
from app.db import get_db
from psycopg2 import Error
from datetime import datetime

summaries_bp = Blueprint('summaries', __name__)

@summaries_bp.route('/monthly', methods=['GET'])
@login_required
def monthly_total():
    
    
    year = request.args.get('year', type=int, default=datetime.now().year)
    month = request.args.get('month', type=int, default=datetime.now().month)

    if month < 1 or month > 12:
        return jsonify({'error': 'Month must be 1-12'}), 400

    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT COALESCE(SUM(amount), 0) AS total
            FROM expenses
            WHERE user_id = %s
              AND EXTRACT(YEAR FROM date) = %s
              AND EXTRACT(MONTH FROM date) = %s
        """, (current_user.id, year, month))

        total = cur.fetchone()[0]
        return jsonify({
            'user_id': current_user.id,
            'year': year,
            'month': month,
            'total_expenses': float(total)
        })
    except Error as e:
        return jsonify({'error': str(e)}), 500
    finally:
        cur.close()


@summaries_bp.route('/category-breakdown', methods=['GET'])
@login_required
def category_breakdown():
    
    year = request.args.get('year', type=int, default=datetime.now().year)
    month = request.args.get('month', type=int, default=datetime.now().month)

    if month < 1 or month > 12:
        return jsonify({'error': 'Month must be between 1 and 12'}), 400

    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT c.name AS category, COALESCE(SUM(e.amount), 0) AS total
            FROM expenses e
            JOIN categories c ON e.category_id = c.id
            WHERE e.user_id = %s
              AND EXTRACT(YEAR FROM e.date) = %s
              AND EXTRACT(MONTH FROM e.date) = %s
            GROUP BY c.name
            ORDER BY total DESC
        """, (current_user.id, year, month))

        rows = cur.fetchall()

        breakdown = [
            {"category": row[0], "total": float(row[1])}
            for row in rows
        ]

        grand_total = sum(item["total"] for item in breakdown)

        return jsonify({
            "year": year,
            "month": month,
            "breakdown": breakdown,
            "grand_total": grand_total
        })

    except Error as e:
        return jsonify({'error': str(e)}), 500
    finally:
        cur.close()