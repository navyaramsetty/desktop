from flask import Flask, render_template, request, redirect, session, url_for, flash
from flask_mail import Mail, Message
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager, create_access_token
from werkzeug.security import generate_password_hash, check_password_hash
from config import Config

import random
import time
import base64
import face_recognition
import numpy as np
import cv2
import pickle

# ---------------- APP INIT ---------------- #
app = Flask(__name__)
app.config.from_object(Config)

# 🔴 VERY IMPORTANT (SESSION FIX)
app.secret_key = "super_secret_key_123"
app.permanent_session_lifetime = 3600

db = SQLAlchemy(app)
mail = Mail(app)
jwt = JWTManager(app)

# ---------------- DATABASE MODEL ---------------- #
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100), unique=True)
    phone = db.Column(db.String(20))
    address = db.Column(db.String(200))
    dob = db.Column(db.String(50))
    password = db.Column(db.String(200))
    face_encoding = db.Column(db.LargeBinary)

# ---------------- CREATE DB ---------------- #
with app.app_context():
    db.create_all()

# ---------------- OTP STORE ---------------- #
otp_store = {}

def generate_otp(email):
    otp = str(random.randint(100000, 999999))
    otp_store[email] = {"otp": otp, "time": time.time()}
    return otp

def verify_otp(email, otp):
    if email not in otp_store:
        return False

    data = otp_store[email]

    if time.time() - data["time"] > 120:
        otp_store.pop(email, None)
        return False

    return data["otp"] == otp

# ---------------- EMAIL ---------------- #
def send_email(to, subject, body):
    try:
        msg = Message(subject, recipients=[to], sender=app.config["MAIL_USERNAME"])
        msg.html = body
        mail.send(msg)
    except Exception as e:
        print("Email Error:", e)

def send_otp_email(email, otp):
    body = f"""
    <h2>OTP Verification</h2>
    <h1 style="color:#4CAF50">{otp}</h1>
    <p>Valid for 2 minutes</p>
    """
    send_email(email, "OTP Verification", body)

def send_user_details_email(user):
    html = render_template(
        "email/user_card.html",
        name=user["name"],
        email=user["email"],
        phone=user["phone"],
        address=user.get("address"),
        dob=user.get("dob")
    )
    send_email(user["email"], "Registration Successful", html)

# ---------------- FACE PROCESS ---------------- #
def get_face_encoding_from_base64(face_data):
    image_bytes = base64.b64decode(face_data.split(",")[1])
    np_img = np.frombuffer(image_bytes, np.uint8)
    frame = cv2.imdecode(np_img, cv2.IMREAD_COLOR)

    encodings = face_recognition.face_encodings(frame)

    if len(encodings) == 0:
        return None

    return encodings[0]

# ---------------- HOME ---------------- #
@app.route("/")
def home():
    return redirect(url_for("register"))

# ---------------- REGISTER ---------------- #
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        email = request.form.get("email")
        face_data = request.form.get("face_data")

        if User.query.filter_by(email=email).first():
            flash("Email already registered")
            return redirect(url_for("register"))

        if not face_data:
            flash("Please capture face")
            return redirect(url_for("register"))

        encoding = get_face_encoding_from_base64(face_data)

        if encoding is None:
            flash("Face not detected")
            return redirect(url_for("register"))

        session["face_encoding"] = pickle.dumps(encoding)

        session["reg_data"] = {
            "name": request.form.get("name"),
            "email": email,
            "password": generate_password_hash(request.form.get("password")),
            "phone": request.form.get("phone"),
            "address": request.form.get("address"),
            "dob": request.form.get("dob")
        }

        otp = generate_otp(email)
        send_otp_email(email, otp)

        return redirect(url_for("verify"))

    return render_template("register.html")

# ---------------- VERIFY OTP ---------------- #
@app.route("/verify", methods=["GET", "POST"])
def verify():

    if "reg_data" not in session:
        return redirect(url_for("register"))

    if request.method == "POST":

        otp = request.form.get("otp")
        email = session["reg_data"]["email"]

        if verify_otp(email, otp):

            data = session["reg_data"]

            new_user = User(
                name=data["name"],
                email=data["email"],
                password=data["password"],
                phone=data["phone"],
                address=data["address"],
                dob=data["dob"],
                face_encoding=session.get("face_encoding")
            )

            db.session.add(new_user)
            db.session.commit()

            send_user_details_email(data)

            session.clear()
            flash("Registration successful. Please login.")
            return redirect(url_for("login"))

        else:
            flash("Invalid or expired OTP")

    return render_template("verify.html")

# ---------------- LOGIN ---------------- #
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        print("LOGIN REQUEST RECEIVED")

        email = request.form.get("email")
        password = request.form.get("password")
        face_data = request.form.get("face_data")

        print("Email:", email)

        user = User.query.filter_by(email=email).first()

        if not user:
            flash("User not found")
            return redirect(url_for("login"))

        if not check_password_hash(user.password, password):
            flash("Wrong password")
            return redirect(url_for("login"))

        if not face_data:
            flash("Face verification required")
            return redirect(url_for("login"))

        stored_encoding = pickle.loads(user.face_encoding)
        login_encoding = get_face_encoding_from_base64(face_data)

        if login_encoding is None:
            flash("Face not detected")
            return redirect(url_for("login"))

        match = face_recognition.compare_faces(
            [stored_encoding], login_encoding, tolerance=0.5
        )

        if not match[0]:
            flash("Face not matched")
            return redirect(url_for("login"))

        session["user"] = email
        session["jwt"] = create_access_token(identity=email)

        print("LOGIN SUCCESS")

        return redirect(url_for("dashboard"))

    return render_template("login.html")

# ---------------- DASHBOARD ---------------- #
@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect(url_for("login"))

    user = User.query.filter_by(email=session["user"]).first()
    return render_template("dashboard.html", user=user)

# ---------------- LOGOUT ---------------- #
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# ---------------- RUN ---------------- #
if __name__ == "__main__":
    app.run(debug=True)
