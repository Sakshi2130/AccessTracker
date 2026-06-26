
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    session
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from db import get_connection
import re
from datetime import datetime

app = Flask(__name__)

app.secret_key = "access_tracker_secret_key"


# -------------------------------
# Activity Logger
# -------------------------------

def log_activity(user_id, activity_type):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO activity_logs
        (user_id, activity_type)
        VALUES (%s, %s)
    """, (user_id, activity_type))

    connection.commit()

    cursor.close()
    connection.close()


# -------------------------------
# Home
# -------------------------------

@app.route("/")
def home():

    if "user_id" in session:
        return redirect("/dashboard")

    return redirect("/login")


# -------------------------------
# Register
# -------------------------------

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form["username"].strip()
        email = request.form["email"].strip()
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]

        if len(username) < 3:

            return """
            <h3>Username must be at least 3 characters long.</h3>
            <a href='/register'>Go Back</a>
            """

        email_pattern = r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'

        if not re.match(email_pattern, email):

            return """
            <h3>Invalid Email Format.</h3>
            <a href='/register'>Go Back</a>
            """

        if len(password) < 8:

            return """
            <h3>Password must be at least 8 characters long.</h3>
            <a href='/register'>Go Back</a>
            """

        if password != confirm_password:

            return """
            <h3>Passwords do not match.</h3>
            <a href='/register'>Go Back</a>
            """

        password_hash = generate_password_hash(password)

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT id
            FROM users
            WHERE email = %s
        """, (email,))

        existing_user = cursor.fetchone()

        if existing_user:

            cursor.close()
            connection.close()

            return """
            <h3>Email already registered.</h3>
            <a href='/register'>Go Back</a>
            """

        cursor.execute("""
            INSERT INTO users
            (
                username,
                email,
                password_hash
            )
            VALUES (%s, %s, %s)
            RETURNING id
        """, (
            username,
            email,
            password_hash
        ))

        user_id = cursor.fetchone()[0]

        connection.commit()

        cursor.close()
        connection.close()

        log_activity(user_id, "REGISTER")

        return redirect("/login")

    return render_template("register.html")


# -------------------------------
# Login
# -------------------------------

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                id,
                username,
                password_hash,
                failed_attempts,
                is_admin
            FROM users
            WHERE email = %s
        """, (email,))

        user = cursor.fetchone()

        if user:

            user_id = user[0]
            username = user[1]
            password_hash = user[2]
            failed_attempts = user[3]
            is_admin = user[4]

            if check_password_hash(password_hash, password):

                cursor.execute("""
                    UPDATE users
                    SET
                        last_login = CURRENT_TIMESTAMP,
                        failed_attempts = 0
                    WHERE id = %s
                """, (user_id,))

                connection.commit()

                session["user_id"] = user_id
                session["username"] = username
                session["is_admin"] = is_admin

                log_activity(user_id, "LOGIN")

                cursor.close()
                connection.close()

                return redirect("/dashboard")

            else:

                print("Wrong password detected for:", email)

                cursor.execute("""
                UPDATE users
                SET failed_attempts = failed_attempts + 1
                WHERE id = %s
                """, (user_id,))

                connection.commit()

                print("Failed attempts updated")


        cursor.close()
        connection.close()

        return """
        <h3>Invalid Credentials</h3>
        <a href='/login'>Try Again</a>
        """

    return render_template("login.html")


# -------------------------------
# Dashboard
# -------------------------------

@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect("/login")

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM users
    """)
    total_users = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM activity_logs
        WHERE activity_type='LOGIN'
    """)
    total_logins = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM activity_logs
    """)
    total_activities = cursor.fetchone()[0]

    cursor.close()
    connection.close()

    return render_template(
        "dashboard.html",
        username=session["username"],
        is_admin=session.get("is_admin"),
        total_users=total_users,
        total_logins=total_logins,
        total_activities=total_activities
    )

# -------------------------------
# Profile Page
# -------------------------------

@app.route("/profile")
def profile():

    if "user_id" not in session:
        return redirect("/login")

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            username,
            email,
            created_at,
            last_login,
            failed_attempts,
            is_admin
        FROM users
        WHERE id = %s
    """, (session["user_id"],))

    user = cursor.fetchone()

    cursor.close()
    connection.close()

    return render_template(
        "profile.html",
        user=user
    )


# -------------------------------
# Activity History
# -------------------------------

@app.route("/activity")
def activity():

    if "user_id" not in session:
        return redirect("/login")

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            activity_type,
            activity_time
        FROM activity_logs
        WHERE user_id = %s
        ORDER BY activity_time DESC
    """, (session["user_id"],))

    activities = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "activity.html",
        activities=activities
    )


# -------------------------------
# Users Search
# -------------------------------

@app.route("/users")
def users():

    if "user_id" not in session:
        return redirect("/login")

    search = request.args.get("search", "")

    connection = get_connection()
    cursor = connection.cursor()

    if search:

        cursor.execute("""
            SELECT
                id,
                username,
                email,
                created_at
            FROM users
            WHERE
                username ILIKE %s
                OR email ILIKE %s
            ORDER BY id
        """, (
            f"%{search}%",
            f"%{search}%"
        ))

    else:

        cursor.execute("""
            SELECT
                id,
                username,
                email,
                created_at
            FROM users
            ORDER BY id
        """)

    users_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "users.html",
        users=users_list,
        search=search
    )


# -------------------------------
# Admin Dashboard
# -------------------------------

@app.route("/admin")
def admin():

    if "user_id" not in session:
        return redirect("/login")

    if not session.get("is_admin"):

        return """
        <h3>Access Denied</h3>
        <a href='/dashboard'>Back</a>
        """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM users
    """)
    total_users = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM activity_logs
    """)
    total_activities = cursor.fetchone()[0]

    cursor.execute(""" 
        SELECT COALESCE(SUM(failed_attempts), 0) 
        FROM users """) 
    failed_users = cursor.fetchone()[0]

    cursor.execute("""
        SELECT
            username,
            email,
            last_login,
            failed_attempts
        FROM users
        ORDER BY id DESC
    """)

    all_users = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "admin.html",
        total_users=total_users,
        total_activities=total_activities,
        failed_users=failed_users,
        all_users=all_users
    )


# -------------------------------
# Logout
# -------------------------------

@app.route("/logout")
def logout():

    if "user_id" in session:

        log_activity(
            session["user_id"],
            "LOGOUT"
        )

    session.clear()

    return redirect("/login")

if __name__ == "__main__":
    app.run(debug=True)