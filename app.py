from flask import Flask, render_template, request, redirect, session, url_for
import mysql.connector

app = Flask( __name__)
app.secret_key = "supersecretkey"   # change to a strong key in production

# ===============================
# Database Connection
# ===============================
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",        # your MySQL username
        password="root",     # your MySQL password
        database="flask_db"   # your database name
    )

# ===============================
# Home Page
# ===============================
@app.route('/')
def home():
    return render_template("index.html")

# ===============================
# Signup
# ===============================
@app.route('/signup', methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]

        db = get_db_connection()
        cursor = db.cursor()
        cursor.execute("INSERT INTO users (username, email, password) VALUES (%s, %s, %s)",
                       (username, email, password))
        db.commit()
        db.close()

        return redirect(url_for("login"))
    return render_template("signup.html")

# ===============================
# Login
# ===============================
@app.route('/login', methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        db = get_db_connection()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s", (username, password))
        user = cursor.fetchone()
        db.close()

        if user:
            session["user_id"] = user["id"]
            return redirect(url_for("quiz"))
        else:
            return "❌ Invalid username or password. Try again."
    return render_template("login.html")

# ===============================
# Quiz Page
# ===============================
@app.route('/quiz', methods=["GET", "POST"])
def quiz():
    if "user_id" not in session:
        return redirect(url_for("login"))

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    if request.method == "POST":
        # Calculate score
        score = 0
        cursor.execute("SELECT * FROM questions")
        questions = cursor.fetchall()

        for q in questions:
            user_answer = request.form.get(f"q{q['id']}")
            if user_answer == q["correct_option"]:
                score += 1

        total = len(questions)
        db.close()
        return render_template("result.html", score=score, total=total)

    # Show quiz questions
    cursor.execute("SELECT * FROM questions")
    questions = cursor.fetchall()
    db.close()
    return render_template("quiz.html", questions=questions)

# ===============================
# Logout
# ===============================
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for("home"))

# ===============================
# Run the App
# ===============================
if __name__ == "__main__":
    app.run(debug=True)