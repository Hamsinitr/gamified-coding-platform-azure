import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, "app.db")

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-key-change-me")
app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{DB_PATH}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# --- Models ---
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    points = db.Column(db.Integer, default=0)
    badge = db.Column(db.String(20), default="Newbie")

class Attempt(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), nullable=False)
    challenge_id = db.Column(db.String(40), nullable=False)
    correct = db.Column(db.Boolean, default=False)

# --- Data ---
import json
with open(os.path.join(BASE_DIR, "challenges.json"), "r", encoding="utf-8") as f:
    CHALLENGES = json.load(f)

def ensure_db():
    if not os.path.exists(DB_PATH):
        db.create_all()
        app.logger.info("Initialized SQLite DB at %s", DB_PATH)

def get_badge(points: int) -> str:
    if points >= 100: return "Gold"
    if points >= 60: return "Silver"
    if points >= 30: return "Bronze"
    return "Newbie"

@app.before_request
def before():
    ensure_db()

# --- Routes ---
@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        if not username:
            flash("Please enter a username.", "error")
            return redirect(url_for("home"))
        user = User.query.filter_by(username=username).first()
        if not user:
            user = User(username=username, points=0, badge="Newbie")
            db.session.add(user)
            db.session.commit()
        session["username"] = username
        return redirect(url_for("profile"))
    top_users = User.query.order_by(User.points.desc()).limit(5).all()
    return render_template("home.html", challenges=CHALLENGES, top_users=top_users)

@app.route("/profile")
def profile():
    username = session.get("username")
    if not username:
        return redirect(url_for("home"))
    user = User.query.filter_by(username=username).first()
    user_attempts = Attempt.query.filter_by(username=username).all()
    return render_template("profile.html", user=user, challenges=CHALLENGES, attempts=user_attempts)

@app.route("/challenge/<cid>", methods=["GET", "POST"])
def challenge(cid):
    username = session.get("username")
    if not username:
        return redirect(url_for("home"))
    ch = next((c for c in CHALLENGES if c["id"] == cid), None)
    if not ch:
        flash("Challenge not found.", "error")
        return redirect(url_for("home"))

    if request.method == "POST":
        answer = request.form.get("answer", "").strip()
        is_correct = False
        # Validate according to type
        if ch["type"] == "mcq":
            is_correct = (answer == ch["correct"])
        else:
            # short answer (case-insensitive match, trim spaces)
            is_correct = (answer.lower() == ch["correct"].lower())

        # Record attempt
        db.session.add(Attempt(username=username, challenge_id=cid, correct=is_correct))

        # Award points if first correct attempt
        user = User.query.filter_by(username=username).first()
        already_correct = Attempt.query.filter_by(username=username, challenge_id=cid, correct=True).first()
        if is_correct and not already_correct:
            user.points += ch.get("points", 10)
            user.badge = get_badge(user.points)
        db.session.commit()

        flash("Correct! +" + str(ch.get("points", 10)) + " points" if is_correct else "Not quite, try again!", 
              "success" if is_correct else "error")
        return redirect(url_for("challenge", cid=cid))

    attempts = Attempt.query.filter_by(username=username, challenge_id=cid).all()
    solved = any(a.correct for a in attempts)
    return render_template("challenge.html", ch=ch, solved=solved)

@app.route("/leaderboard")
def leaderboard():
    users = User.query.order_by(User.points.desc(), User.username.asc()).all()
    return render_template("leaderboard.html", users=users)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
