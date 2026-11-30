
from flask import Blueprint, jsonify, request
from flask_login import (
    current_user,
    login_required,
    login_user,
    logout_user
)

from models import db
from models.user_model import UserModel


auth_bp = Blueprint("auth", __name__)


# USER REGISTRATION
@auth_bp.route("/api/register", methods=["POST"])
def register_user():

    data = request.get_json(silent=True) or {}

    username = data.get("username", "")
    email = data.get("email", "")
    password = data.get("password", "")

    if not all(
        isinstance(value, str)
        for value in [username, email, password]
    ):
        return jsonify({
            "error": "All fields must contain text."
        }), 400

    username = username.strip()
    email = email.strip().lower()

    if not username or not email or not password:
        return jsonify({
            "error": "All fields are required."
        }), 400

    if len(password) < 8:
        return jsonify({
            "error": "Password must contain at least 8 characters."
        }), 400

    existing_user = UserModel.query.filter(
        (UserModel.username == username) |
        (UserModel.email == email)
    ).first()

    if existing_user:
        return jsonify({
            "error": "Username or email is already registered."
        }), 409

    try:
        user = UserModel(
            username=username,
            email=email
        )

        user.set_password(password)

        db.session.add(user)
        db.session.commit()

        return jsonify({
            "message": "Account created successfully! You can now log in."
        }), 201

    except Exception as error:
        db.session.rollback()

        return jsonify({
            "error": f"Could not create account: {error}"
        }), 500


# USER LOGIN
@auth_bp.route("/api/login", methods=["POST"])
def login():

    data = request.get_json(silent=True) or {}

    username = data.get("username", "")
    password = data.get("password", "")

    if not isinstance(username, str) or not isinstance(password, str):
        return jsonify({
            "error": "Invalid login information."
        }), 400

    username = username.strip()

    if not username or not password:
        return jsonify({
            "error": "Username and password are required."
        }), 400

    user = UserModel.query.filter_by(
        username=username
    ).first()

    if user is None or not user.check_password(password):
        return jsonify({
            "error": "Incorrect username or password."
        }), 401

    login_user(user)

    return jsonify({
        "message": f"Welcome back, {user.username}!"
    }), 200


# USER LOGOUT
@auth_bp.route("/api/logout", methods=["POST"])
@login_required
def logout():

    logout_user()

    return jsonify({
        "message": "Logged out successfully!"
    }), 200


# CURRENT USER API
@auth_bp.route("/api/me", methods=["GET"])
def current_user_api():

    if current_user.is_authenticated:
        return jsonify({
            "logged_in": True,
            "user": {
                "user_id": current_user.user_id,
                "username": current_user.username,
                "email": current_user.email
            }
        }), 200

    return jsonify({
        "logged_in": False,
        "user": None
    }), 200
