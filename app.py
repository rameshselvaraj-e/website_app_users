from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)
app.secret_key = "change-me"

db_config = {
        "host": "localhost",
        "user": "ramesh",
        "password": "Admin@123",
        "database": "demo",
        }


def get_conn():
    return mysql.connector.connect(**db_config)


# --------- LIST (READ) ---------
@app.route("/")
@app.route("/users")
def list_users():
    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT id, name, email, mobile FROM users ORDER BY id DESC")
    users = cur.fetchall()
    cur.close()
    conn.close()
    return render_template("users_list.html", users=users)

# --------- CREATE: show form ---------
@app.route("/users/new")
def new_user():
    return render_template("user_form.html", user=None)


# --------- CREATE: handle submit ---------
@app.route("/users", methods=["POST"])
def create_user():
    name = request.form.get("name")
    email = request.form.get("email")
    mobile = request.form.get("mobile")

    if not name or not email:
        flash("Name and email are required", "error")
        return redirect(url_for("new_user"))

    try:
        conn = get_conn()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO users (name, email, mobile) VALUES (%s, %s, %s)",
            (name, email, mobile),
        )
        conn.commit()
        cur.close()
        conn.close()
        flash("User created successfully", "success")
    except Error as e:
        flash(f"Error creating user: {e}", "error")

    return redirect(url_for("list_users"))


# --------- EDIT: show form ---------
@app.route("/users/<int:user_id>/edit")
def edit_user(user_id):
    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT id, name, email, mobile FROM users WHERE id = %s", (user_id,))
    user = cur.fetchone()
    cur.close()
    conn.close()

    if not user:
        flash("User not found", "error")
        return redirect(url_for("list_users"))

    return render_template("user_form.html", user=user)


# --------- UPDATE: handle submit ---------
@app.route("/users/<int:user_id>", methods=["POST"])
def update_user(user_id):
    # Using POST + hidden _method=PUT in form (or you could use actual PUT with JS)
    method = request.form.get("_method", "").upper()
    if method == "DELETE":
        return delete_user(user_id)

    name = request.form.get("name")
    email = request.form.get("email")
    mobile = request.form.get("mobile")

    if not name or not email:
        flash("Name and email are required", "error")
        return redirect(url_for("edit_user", user_id=user_id))

    try:
        conn = get_conn()
        cur = conn.cursor()
        cur.execute(
            "UPDATE users SET name = %s, email = %s, mobile = %s WHERE id = %s",
            (name, email, mobile, user_id),
        )
        conn.commit()
        affected = cur.rowcount
        cur.close()
        conn.close()

        if affected == 0:
            flash("User not found", "error")
        else:
            flash("User updated successfully", "success")
    except Error as e:
        flash(f"Error updating user: {e}", "error")

    return redirect(url_for("list_users"))


# --------- DELETE ---------
@app.route("/users/<int:user_id>/delete", methods=["POST"])
def delete_user(user_id):
    try:
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("DELETE FROM users WHERE id = %s", (user_id,))
        conn.commit()
        affected = cur.rowcount
        cur.close()
        conn.close()

        if affected == 0:
            flash("User not found", "error")
        else:
            flash("User deleted successfully", "success")
    except Error as e:
        flash(f"Error deleting user: {e}", "error")

    return redirect(url_for("list_users"))


if __name__ == "__main__":
    app.run(host='192.168.73.128', port=8000, debug=True)

