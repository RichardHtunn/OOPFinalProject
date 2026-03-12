# Libraries
# we need Flask, Sql, Hash Functions 
import flask
import Levenshtein
import sqlite3
from functools import wraps
from flask import Flask, request, render_template, jsonify, redirect, session, url_for
from flask_session import Session 
from werkzeug.security import check_password_hash,generate_password_hash

app = Flask(__name__)


app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# link to database
db = sqlite3.connect("")

def login_required(f):
    @wraps(f)
    def decorated_function(*args,**kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


app.route("/login", methods=["GET", "POST"])
def login():
    """Log user in"""
    # Forget any user_id
    session.clear()

    # User reached route via POST (as by submitting a form via POST)
    if request.method != "POST":
        return render_template("login.html")
    else:
        # Ensure username was submitted
        if not request.form.get("username"):
            return jsonify({"error": "All fields are required!"})

        # Ensure password was submitted
        elif not request.form.get("password") and request.form.get("password") != "":
            return jsonify({"error": "Password is required!"})

        # Query database for username
        rows = db.execute(
            "SELECT * FROM users WHERE username = ?", request.form.get("username")
        )

        # Ensure username exists and password is correct
        if len(rows) != 1 or not check_password_hash(
            rows[0]["hash"], request.form.get("password")
        ):
            return jsonify({"error": "Invalid username or password!"})

        # Remember which user has logged in
        session["user_id"] = rows[0]["id"]

        # Redirect user to home page
        return redirect("/")


@login_required
@app.route("/logout")
def logout():
    """Log user out"""
    session.clear()
    return redirect("/")

# register the user
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method != 'POST':
        return render_template("register.html")
    else:
        username = request.form.get("username")
        password = request.form.get("password")
        confirmation = request.form.get("confirmation")


        # Input Validation
        if not username or not password or not confirmation:
            return jsonify({"error": "All fields are required!"}), 400
        
        elif password != confirmation:
            return jsonify({"erorr": "Passwords needs to be matched"})
        else:
            is_valid, message = password_check(password)
            color = "green" if is_valid else "red"
            if is_valid:
                message = "Password is strong enough"
            hash = generate_password_hash(password)
            try:
                db.execute(
                    "INSERT INTO users (username, hash) VALUES (?, ?)",
                    username, hash
                )
                user_id = db.execute("SELECT last_insert_rowid()")[0]["last_insert_rowid()"]
                # I create a query of gamescores for the newly registered user
                db.execute(
                    "INSERT INTO old_passwords (user_id, password) VALUES (?, ?)", 
                    user_id, password
                )
                return redirect('/')
            except ValueError:
                return jsonify({"error": "Username already exists. Please choose a different username."})


def password_check(password):
    SpecialSym = ['$', '@', '#', '%']
    val = True
    message = ""

    if len(password) < 6:
        message = "Length should be at least 6"
        val = False

    if len(password) > 20:
        message = "Length should not be greater than 20"
        val = False

    if not any(char.isdigit() for char in password):
        message = "Password should have at least one numeral"
        val = False

    if not any(char.isupper() for char in password):
        message = "Password should have at least one uppercase letter"
        val = False

    if not any(char.islower() for char in password):
        message = "Password should have at least one lowercase letter"
        val = False

    if not any(char in SpecialSym for char in password):
        message = "Password should have at least one of the symbols $@#%"
        val = False

    return val, message

@app.route('/check', methods=['POST'])
def check_password():
    password = request.form.get("password")
    is_valid, message = password_check(password)

    color = "green" if is_valid else "red"
    if is_valid:
        message = "Password is Valid"
    return render_template("password.html", message=message, color=color)



@app.route("/changepass", methods=["GET", "POST"])
@login_required
def changepass():
    user_id = session["user_id"]

    if request.method == "GET":
        return render_template("pass_change.html")

    if request.method == "POST":
        current_password = request.form.get("current_password")
        new_password_a = request.form.get("new_password_a")
        new_password_b = request.form.get("confirmation")

        # Check if fields are filled
        if not current_password or not new_password_a or not new_password_b:
            return jsonify({"error": "All fields are required!"}), 400

        # Get the hash of the current password from the database
        original_hash = db.execute("SELECT hash FROM users WHERE id=?", user_id)

        # Validate the current password
        if not check_password_hash(original_hash[0]["hash"], current_password):
            return jsonify({"error": "Incorrect current password!"}), 400

        # Check if new password and confirmation match
        if new_password_a != new_password_b:
            return jsonify({"error": "Passwords do not match!"}), 400

        # Check password strength (using your password_check function)
        is_valid, message = password_check(new_password_a)
        if not is_valid:
            return jsonify({"error": message}), 400

        # check if the new password is similar to old ones
        if check_oldpw(new_password_a):
            # Insert changed password into old_passwords table.
            db.execute("INSERT INTO old_passwords (user_id, password) VALUES (?,?)",
                       user_id, new_password_a)
        else:
            return jsonify({"error": "New password is too similar to previous ones."}), 400
        # Generate hash for the new password
        final_hash = generate_password_hash(new_password_a)

        # Update the new password in the database
        db.execute("UPDATE users SET hash=? WHERE id=?", final_hash, user_id)
        return redirect("/login")


def check_oldpw(new_password):
    # get the currently logged in user_id
    user_id = session["user_id"]
    # then try to get the old_passwords stored under this user_id
    threshold = 3
    rows = db.execute("SELECT password FROM old_passwords WHERE user_id = ?", user_id)
    for row in rows:
        distance = Levenshtein.distance(new_password, row["password"])
        if distance < threshold:
            return False
        else:
            return True


if __name__ == '__main__':
    app.run(debug=True)