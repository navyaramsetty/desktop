from flask import Blueprint, jsonify

user_bp = Blueprint("user", __name__)

@user_bp.route("/")
def get_users():
    return jsonify({"message": "List of users"})
