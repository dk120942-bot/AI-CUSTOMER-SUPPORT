"""
Chatbot Routes for AI Customer Support Bot
"""

from flask import Blueprint, render_template, request, redirect, session, jsonify
import re

chatbot_bp = Blueprint('chatbot', __name__)

def init_chatbot_routes(app, db, cursor, model):
    """Initialize chatbot routes"""
    
    @app.route('/dashboard')
    def dashboard():
        if 'user_id' not in session:
            return redirect('/')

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

    @app.route('/send_message', methods=['POST'])
    def send_message():
        if 'user_id' not in session:
            return redirect('/')

        message = request.form.get('message', '').strip()
        
        if not message:
            return redirect('/dashboard')

        bot_reply = None

        # Check FAQ first
        faq_query = """
        SELECT answer
        FROM faq
        WHERE question LIKE %s
        """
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
                bot_reply = f"I'm having trouble processing your request. Please try again."

        # Save to database
        if bot_reply:
            query = """
            INSERT INTO chat_history
            (user_id, question, answer)
            VALUES (%s, %s, %s)
            """
            values = (session['user_id'], message, bot_reply)
            cursor.execute(query, values)
            db.commit()

        return redirect('/dashboard')

    @app.route('/api/chat', methods=['POST'])
    def api_chat():
        if 'user_id' not in session:
            return jsonify({"error": "Login Required"}), 401

        message = request.form.get('message', '').strip()
        
        if not message:
            return jsonify({"error": "Message cannot be empty"}), 400

        bot_reply = None

        # Check FAQ first
        faq_query = """
        SELECT answer
        FROM faq
        WHERE question LIKE %s
        """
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
                    """
                    SELECT amount, status
                    FROM payments
                    WHERE transaction_id=%s
                    """,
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
                        """
                        SELECT product_name, status
                        FROM orders
                        WHERE order_id=%s
                        """,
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
                        bot_reply = f"I'm having trouble processing your request. Please try again."

        # Save to database
        if bot_reply:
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

    @app.route('/track_order', methods=['POST'])
    def track_order():
        order_id = request.form.get('order_id', '').strip()

        if not order_id:
            return jsonify({"error": "Order ID is required"})

        query = """
        SELECT id, user_id, product_name, status
        FROM orders
        WHERE order_id=%s
        """
        cursor.execute(query, (order_id,))
        order = cursor.fetchone()

        if order:
            return jsonify({
                "status": order[3],
                "product": order[2]
            })

        return jsonify({
            "error": "Order Not Found"
        })
