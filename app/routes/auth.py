from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from ..models import User
from .. import DB

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if not username or not password:
            flash('Provide username and password')
            return redirect(url_for('auth.register'))

        existing = User.query.filter_by(username=username).first()
        if existing:
            flash('Username already exists')
            return redirect(url_for('auth.register'))

        user = User(username=username, password=generate_password_hash(password))
        DB.session.add(user)
        DB.session.commit()
        flash('Registration successful. Please log in.')
        return redirect(url_for('auth.login'))

    return render_template('register.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if not user or not check_password_hash(user.password, password):
            flash('Invalid credentials')
            return redirect(url_for('auth.login'))
        session['user_id'] = user.id
        session['username'] = user.username
        flash('Logged in')
        return redirect(url_for('chatbot.chat'))

    return render_template('login.html')


@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('Logged out')
    return redirect(url_for('auth.login'))