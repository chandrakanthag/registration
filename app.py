from flask import Flask, render_template, request, redirect, url_for, flash
import os, random
from datetime import datetime, timedelta
from flask_mail import Mail, Message
from dotenv import load_dotenv
from flask_login import (
    LoginManager, login_user, logout_user,
    login_required, current_user
    )
from werkzeug.security import generate_password_hash, check_password_hash

from models import db, User
from flask import session
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

# -------------------- LOAD ENV --------------------
load_dotenv()

# -------------------- APP SETUP --------------------
app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///users.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# MAIL CONFIG
app.config["MAIL_SERVER"] = "smtp.gmail.com"
app.config["MAIL_PORT"] = 587
app.config["MAIL_USE_TLS"] = True
app.config["MAIL_USERNAME"] = os.getenv("MAIL_USERNAME")
app.config["MAIL_PASSWORD"] = os.getenv("MAIL_PASSWORD")

db.init_app(app)
mail = Mail(app)

login_manager = LoginManager(app)
login_manager.login_view = "login"

limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=["3 per 30 seconds"]
)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# -------------------- ROUTES --------------------

def get_client_ip():
    if request.headers.get("X-Forwarded-For"):
        return request.headers.get("X-Forwarded-For").split(",")[0]
    return request.remote_addr


@app.route("/")
def home():
    return render_template("index.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form["email"]
        password = generate_password_hash(request.form["password"])

        if User.query.filter_by(email=email).first():
            flash("User already exists")
            return redirect(url_for("register"))

        otp = str(random.randint(100000, 999999))

        user = User(
            email=email,
            password=password,
            otp=otp,
            otp_created_at=datetime.utcnow()
        )

        db.session.add(user)
        db.session.commit()

        msg = Message(
            "Your OTP Verification Code",
            sender=app.config["MAIL_USERNAME"],
            recipients=[email],
            body=f"Your OTP is: {otp}"
        )
        mail.send(msg)

        flash("OTP sent to your email")
        return redirect(url_for("verify_otp", user_id=user.id))

    return render_template("register.html")

@app.route("/verify/<int:user_id>", methods=["GET", "POST"])
def verify_otp(user_id):
    user = User.query.get_or_404(user_id)

    if request.method == "POST":
        entered_otp = request.form["otp"]

        if datetime.utcnow() - user.otp_created_at > timedelta(minutes=5):
            flash("OTP expired")
            return redirect(url_for("register"))

        if entered_otp == user.otp:
            user.is_verified = True
            user.otp = None
            db.session.commit()
            flash("Email verified. Please login.")
            return redirect(url_for("login"))

        flash("Invalid OTP")

    return render_template("verify_otp.html")

@app.route("/login", methods=["GET", "POST"])
@limiter.limit("3 per 30 seconds")
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            if not user.is_verified:
                flash("Verify registration OTP first")
                return redirect(url_for("login"))

            # Generate LOGIN OTP
            otp = str(random.randint(100000, 999999))
            user.otp = otp
            user.otp_created_at = datetime.utcnow()
            db.session.commit()

            # Send OTP email
            msg = Message(
                "Login OTP Verification",
                sender=app.config["MAIL_USERNAME"],
                recipients=[email],
                body=f"Your login OTP is: {otp}"
            )
            mail.send(msg)

            flash("Login OTP sent to your email")
            return redirect(url_for("verify_login_otp", user_id=user.id))

        flash("Invalid email or password")

    return render_template("login.html")

@app.route("/verify-login-otp/<int:user_id>", methods=["GET", "POST"])
def verify_login_otp(user_id):
    user = User.query.get_or_404(user_id)

    if request.method == "POST":
        entered_otp = request.form["otp"]

        # Expiry check (5 minutes)
        if datetime.utcnow() - user.otp_created_at > timedelta(minutes=5):
            flash("OTP expired. Please login again.")
            return redirect(url_for("login"))

        if entered_otp == user.otp:
            user.otp = None
            db.session.commit()

            session.permanent = True
            login_user(user)
            return redirect(url_for("dashboard"))

        flash("Invalid OTP")

    return render_template("verify_otp.html")


@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html", user=current_user)

@app.route("/logout")
@login_required
def logout():
    logout_user()
    session.clear()
    return redirect(url_for("login"))

@app.after_request
def add_no_cache_headers(response):
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, private"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response


# -------------------- RUN --------------------
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(host="0.0.0.0", port=5000, debug=True)
