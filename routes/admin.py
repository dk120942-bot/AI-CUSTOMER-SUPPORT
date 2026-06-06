"""
Admin Routes for AI Customer Support Bot
"""

from flask import Blueprint, render_template, request, session, jsonify, redirect

admin_bp = Blueprint('admin', __name__)

def init_admin_routes(app, db, cursor):
    """Initialize admin routes"""
    
    @app.route('/admin')
    def admin():
        try:
            cursor.execute("SELECT COUNT(*) FROM users")
            total_users = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM chat_history")
            total_chats = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM orders")
            total_orders = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM payments")
            total_payments = cursor.fetchone()[0]

            cursor.execute("SELECT id, name, email FROM users")
            user_list = cursor.fetchall()

            cursor.execute("""
            SELECT id, question, answer
            FROM chat_history
            ORDER BY id DESC
            LIMIT 10
            """)
            recent_chats = cursor.fetchall()

            return render_template(
                'admin.html',
                users=total_users,
                chats=total_chats,
                orders=total_orders,
                payments=total_payments,
                user_list=user_list,
                recent_chats=recent_chats
            )
        except Exception as e:
            return f"Error loading admin dashboard: {str(e)}"

    @app.route('/api/admin/stats', methods=['GET'])
    def get_admin_stats():
        try:
            cursor.execute("SELECT COUNT(*) FROM users")
            total_users = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM chat_history")
            total_chats = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM orders")
            total_orders = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM payments")
            total_payments = cursor.fetchone()[0]

            return jsonify({
                "users": total_users,
                "chats": total_chats,
                "orders": total_orders,
                "payments": total_payments
            })
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    @app.route('/feedback', methods=['POST'])
    def feedback():
        if 'user_id' not in session:
            return jsonify({"error": "Login Required"}), 401

        rating = request.form.get('rating', 0)

        try:
            cursor.execute(
                """
                INSERT INTO feedback
                (user_id, rating)
                VALUES (%s, %s)
                """,
                (session['user_id'], int(rating))
            )
            db.commit()
            return jsonify({"status": "success"})
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    @app.route('/profile')
    def profile():
        if 'user_id' not in session:
            return redirect('/')

        cursor.execute(
            """
            SELECT name, email
            FROM users
            WHERE id=%s
            """,
            (session['user_id'],)
        )
        user = cursor.fetchone()

        return render_template(
            'profile.html',
            user=user
        )
