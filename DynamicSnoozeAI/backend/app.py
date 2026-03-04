from flask import Flask
from routes.alarm_routes import alarm_bp
from routes.user_routes import user_bp

app = Flask(__name__)

# Register blueprints
app.register_blueprint(alarm_bp, url_prefix="/alarms")
app.register_blueprint(user_bp, url_prefix="/users")

from flask import render_template

@app.route("/")
def home():
    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True)
