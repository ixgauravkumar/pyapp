from flask import Flask, render_template, request, redirect, session, url_for, send_file
from flask_sqlalchemy import SQLAlchemy
from functools import wraps
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
import os

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "change-this-in-production")

# ========================
# DATABASE CONFIG (GENERAL)
# ========================

DB_USER = os.getenv("DB_USER", "flaskuser")
DB_PASSWORD = os.getenv("DB_PASSWORD", "flaskpass")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "userdb")

app.config["SQLALCHEMY_DATABASE_URI"] = (
    f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)
# ========================
# DATABASE MODEL
# ========================
class Account(db.Model):
    __tablename__ = "accounts"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), nullable=False, unique=True)
    password = db.Column(db.String(100), nullable=False)

# Create tables
with app.app_context():
    db.create_all()

# ========================
# LOGIN REQUIRED DECORATOR
# ========================
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user" not in session:
            return redirect("/login")
        return f(*args, **kwargs)
    return decorated_function

# ========================
# ROUTES
# ========================

@app.route("/")
def home():
    return render_template("home.html")


# ========================
# REGISTER
# ========================
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        # Check if user exists
        existing = Account.query.filter_by(username=username).first()
        if existing:
            return "Username already exists"

        new_user = Account(username=username, password=password)
        db.session.add(new_user)
        db.session.commit()

        return redirect("/login")

    return render_template("register.html")


# ========================
# LOGIN
# ========================
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        user = Account.query.filter_by(username=username, password=password).first()

        if user:
            session["user"] = user.username
            return redirect("/dashboard")
        else:
            return "Invalid Credentials"

    return render_template("login.html")


# ========================
# DASHBOARD
# ========================
@app.route("/dashboard")
@login_required
def dashboard():
    total_engineers = Account.query.count()

    # Fake project stats (can later connect to DB)
    active_projects = 25
    steel_tons = 1200

    return render_template(
        "dashboard.html",
        total_engineers=total_engineers,
        active_projects=active_projects,
        steel_tons=steel_tons
    )


# ========================
# LOGOUT
# ========================
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/")


# ========================
# PDF EXPORT (BBS SAMPLE)
# ========================
@app.route("/export-pdf")
@login_required
def export_pdf():

    file_path = "bbs_report.pdf"
    doc = SimpleDocTemplate(file_path, pagesize=A4)
    elements = []

    styles = getSampleStyleSheet()
    elements.append(Paragraph("Bar Bending Schedule Report", styles['Heading1']))
    elements.append(Spacer(1, 20))
    elements.append(Paragraph("Engineer: " + session["user"], styles['Normal']))
    elements.append(Paragraph("Active Projects: 25", styles['Normal']))
    elements.append(Paragraph("Steel Calculated: 1200 Tons", styles['Normal']))

    doc.build(elements)

    return send_file(file_path, as_attachment=True)


# ========================
# RUN APP
# ========================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

