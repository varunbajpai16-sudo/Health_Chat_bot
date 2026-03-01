import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

DB = SQLAlchemy()


def create_app(test_config=None):
    app = Flask(__name__, template_folder='templates', static_folder='static')

    # Basic config
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///chatbot.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    DB.init_app(app)

    # Import models so they are registered
    from . import models

    # Blueprints
    from .routes.auth import auth_bp
    from .routes.chatbot import chatbot_bp
    from .routes.info import info_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(chatbot_bp)
    app.register_blueprint(info_bp)

    # Create DB tables if they don't exist
    with app.app_context():
        DB.create_all()

    return app