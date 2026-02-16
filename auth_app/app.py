from flask import Flask, render_template, request, redirect, session
from pymongo import MongoClient
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "supersecretkey123"

# MongoDB Connection
client = MongoClient("mongodb://localhost:27017/")
db = client["auth_db"]
users = db["users"]

# ---------------- HOME ----------------
@app.route('/')
def home():
    return redirect('/login')

# ---------------- SIGNUP ----------------
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = generate_password_hash(request.form['password'])

        # Default grades added automatically
        grades = {
            "DSA": "A",
            "DBMS": "A+",
            "OS": "B+"
        }

        users.insert_one({
            "username": username,
            "email": email,
            "password": password,
            "grades": grades
        })

        return redirect('/login')

    return render_template("signup.html")

# ---------------- LOGIN ----------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        user = users.find_one({"username": username})

        if user and check_password_hash(user['password'], password):
            session['username'] = username
            return redirect('/dashboard')
        else:
            return "Invalid Username or Password"

    return render_template("login.html")

# ---------------- DASHBOARD ----------------
@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect('/login')

    return render_template("dashboard.html", username=session['username'])

# ---------------- PROFILE (UPDATE EMAIL + PASSWORD) ----------------
@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if 'username' not in session:
        return redirect('/login')

    user = users.find_one({"username": session['username']})

    if request.method == 'POST':
        new_email = request.form['email']
        old_password = request.form['old_password']
        new_password = request.form['new_password']

        # Verify old password
        if not check_password_hash(user['password'], old_password):
            return "Old password is incorrect"

        # Hash new password
        hashed_new_password = generate_password_hash(new_password)

        users.update_one(
            {"username": session['username']},
            {"$set": {
                "email": new_email,
                "password": hashed_new_password
            }}
        )

        return redirect('/dashboard')

    return render_template("profile.html", user=user)

# ---------------- GRADES ----------------
@app.route('/grades')
def grades():
    if 'username' not in session:
        return redirect('/login')

    user = users.find_one({"username": session['username']})
    return render_template("grades.html", user=user)

# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect('/login')

if __name__ == "__main__":
    app.run(debug=True)
