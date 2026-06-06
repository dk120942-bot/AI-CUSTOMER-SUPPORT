from flask import Flask, render_template, request, redirect, session, jsonify
import mysql.connector
import re
from werkzeug.security import generate_password_hash, check_password_hash
import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "mysecretkey")

# MySQL Connection
try:
    db = mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", "Root@123"),
        database=os.getenv("DB_NAME", "ai_support_bot")
    )
except mysql.connector.Error as err:
    print(f"Error connecting to database: {err}")
    db = None

# Configure Gemini API
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found in environment variables")

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-2.5-flash")

if db:
    cursor = db.cursor()
else:
    cursor = None


@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()

        if not email or not password:
            return render_template('login.html', error="Email and password are required")

        try:
            query = "SELECT * FROM users WHERE email=%s"
            cursor.execute(query, (email,))
            user = cursor.fetchone()

            if user and check_password_hash(user[3], password):
                session['user_id'] = user[0]
                session['user_name'] = user[1]
                return redirect('/dashboard')
            else:
                return render_template('login.html', error="Invalid Email or Password")
        except Exception as e:
            return render_template('login.html', error=f"Login error: {str(e)}")

    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()

        if not name or not email or not password:
            return render_template('register.html', error="All fields are required")

        try:
            hashed_password = generate_password_hash(password)
            query = "INSERT INTO users(name,email,password) VALUES(%s,%s,%s)"
            values = (name, email, hashed_password)
            cursor.execute(query, values)
            db.commit()
            return redirect('/')
        except Exception as e:
            return render_template('register.html', error=f"Registration failed: {str(e)}")

    return render_template('register.html')


@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect('/')

    try:
        query = """
        SELECT id, question, answer
        FROM chat_history
        WHERE user_id=%s
        ORDER BY id DESC
        """
        cursor.execute(query, (session['user_id'],))
        chats = cursor.fetchall()

        return render_template(
            'chatbot.html',
            username=session.get('user_name', 'User'),
            chats=chats
        )
    except Exception as e:
        return f"Error loading dashboard: {str(e)}"


@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')


@app.route('/send_message', methods=['POST'])
def send_message():
    if 'user_id' not in session:
        return redirect('/')

    message = request.form.get('message', '').strip()

    if not message:
        return redirect('/dashboard')

    bot_reply = None

    try:
        # Check FAQ first
        faq_query = "SELECT answer FROM faq WHERE question LIKE %s"
        cursor.execute(faq_query, ('%' + message.lower() + '%',))
        faq_result = cursor.fetchone()

        if faq_result:
            bot_reply = faq_result[0]
        else:
            # Generate AI response
            prompt = f"""
You are an AI Customer Support Assistant.

Your responsibilities:
- Answer customer support questions.
- Help with service-related queries.
- Help with order-related queries.
- Help with payment-related queries.
- Be friendly and professional.
- Keep answers clear and concise.

User Question:
{message}
"""
            try:
                response = model.generate_content(prompt)
                bot_reply = response.text
            except Exception as e:
                bot_reply = "I'm having trouble processing your request. Please try again."

        # Save to database
        if bot_reply:
            query = """
            INSERT INTO chat_history
            (user_id, question, answer)
            VALUES (%s, %s, %s)
            """
            cursor.execute(query, (session['user_id'], message, bot_reply))
            db.commit()

    except Exception as e:
        return f"Error: {str(e)}"

    return redirect('/dashboard')


@app.route('/api/chat', methods=['POST'])
def api_chat():
    if 'user_id' not in session:
        return jsonify({"error": "Login Required"}), 401

    message = request.form.get('message', '').strip()

    if not message:
        return jsonify({"error": "Message cannot be empty"}), 400

    bot_reply = None

    try:
        # Check FAQ first
        faq_query = "SELECT answer FROM faq WHERE question LIKE %s"
        cursor.execute(faq_query, ('%' + message.lower() + '%',))
        faq_result = cursor.fetchone()

        if faq_result:
            bot_reply = faq_result[0]
        else:
            # Check for transaction ID
            payment_match = re.search(r'TXN\d+', message.upper())
            if payment_match:
                txn_id = payment_match.group()
                cursor.execute(
                    "SELECT amount, status FROM payments WHERE transaction_id=%s",
                    (txn_id,)
                )
                payment = cursor.fetchone()

                if payment:
                    bot_reply = f"Transaction ID: {txn_id}\nAmount: ₹{payment[0]}\nStatus: {payment[1]}"
                else:
                    bot_reply = "Transaction not found."
            else:
                # Check for order ID
                order_match = re.search(r'ORD\d+', message.upper())
                if order_match:
                    order_id = order_match.group()
                    cursor.execute(
                        "SELECT product_name, status FROM orders WHERE order_id=%s",
                        (order_id,)
                    )
                    order = cursor.fetchone()

                    if order:
                        bot_reply = f"Order ID: {order_id}\nProduct: {order[0]}\nStatus: {order[1]}"
                    else:
                        bot_reply = "Order not found."
                else:
                    # Generate AI response
                    prompt = f"""
You are an AI Customer Support Assistant.
Answer customer support, payment, order and general questions professionally.

User Question:
{message}
"""
                    try:
                        response = model.generate_content(prompt)
                        bot_reply = response.text
                    except Exception as e:
                        bot_reply = "I'm having trouble processing your request. Please try again."

        # Ensure we always return an answer string
        if bot_reply is None:
            bot_reply = "I'm sorry, I couldn't generate a response right now. Please try again."

        # Save to database
        query = """
        INSERT INTO chat_history
        (user_id, question, answer)
        VALUES (%s, %s, %s)
        """
        cursor.execute(query, (session['user_id'], message, bot_reply))
        db.commit()

        return jsonify({
            "question": message,
            "answer": bot_reply
        })

    except Exception as e:
        return jsonify({"error": str(e), "answer": "I'm sorry, I couldn't generate a response right now."}), 500


@app.route('/track_order', methods=['POST'])
def track_order():
    order_id = request.form.get('order_id', '').strip()

    if not order_id:
        return jsonify({"error": "Order ID is required"})

    try:
        query = "SELECT id, user_id, product_name, status FROM orders WHERE order_id=%s"
        cursor.execute(query, (order_id,))
        order = cursor.fetchone()

        if order:
            return jsonify({
                "status": order[3],
                "product": order[2]
            })

        return jsonify({"error": "Order Not Found"})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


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

    try:
        cursor.execute(
            "SELECT name, email FROM users WHERE id=%s",
            (session['user_id'],)
        )
        user = cursor.fetchone()

        return render_template('profile.html', user=user)
    except Exception as e:
        return f"Error loading profile: {str(e)}"


@app.errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404


@app.errorhandler(500)
def server_error(error):
    return render_template('500.html'), 500


if __name__ == '__main__':
    app.run(debug=True)
