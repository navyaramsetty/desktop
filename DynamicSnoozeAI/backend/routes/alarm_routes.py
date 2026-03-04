from flask import Blueprint, jsonify

alarm_bp = Blueprint("alarm", __name__)

@alarm_bp.route("/")
def get_alarms():
    return jsonify({"message": "List of alarms"})
