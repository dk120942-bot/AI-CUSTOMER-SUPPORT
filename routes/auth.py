"""
Authentication Routes for AI Customer Support Bot
"""

from flask import Blueprint, render_template, request, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash

auth_bp = Blueprint('auth', __name__)

def init_auth_routes(app, db, cursor):
    """Initialize authentication routes"""
    
    @app.route('/', methods=['GET', 'POST'])
    def login():
        if request.method == 'POST':
            email = request.form.get('email', '').strip()
            password = request.form.get('password', '').strip()
            
            if not email or not password:
                return "Email and password are required"
            
            query = "SELECT * FROM users WHERE email=%s"
            cursor.execute(query, (email,))
            user = cursor.fetchone()

            if user and check_password_hash(user[3], password):
                session['user_id'] = user[0]
                session['user_name'] = user[1]
                return redirect('/dashboard')
            else:
                return "Invalid Email or Password"

        return render_template('login.html')

    @app.route('/register', methods=['GET', 'POST'])
    def register():
        if request.method == 'POST':
            name = request.form.get('name', '').strip()
            email = request.form.get('email', '').strip()
            password = request.form.get('password', '').strip()
            
            if not name or not email or not password:
                return "All fields are required"
            
            hashed_password = generate_password_hash(password)
            
            try:
                query = "INSERT INTO users(name,email,password) VALUES(%s,%s,%s)"
                values = (name, email, hashed_password)
                cursor.execute(query, values)
                db.commit()
                return redirect('/')
            except Exception as e:
                return f"Registration failed: {str(e)}"

        return render_template('register.html')

    @app.route('/logout')
    def logout():
        session.clear()
        return redirect('/')
