from flask import render_template, request, redirect, url_for, session
from auth import auth_bp
from auth.user_model import (
    get_user_by_username,
    create_user,
    verify_password
)

@auth_bp.route("/auth", methods=["GET", "POST"])
def auth():
    mode = request.args.get("mode", "login")
    error = None

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if mode == "login":
            user = get_user_by_username(username)

            if user and verify_password(user["password_hash"], password):
                session["user_id"] = user["id"]
                session["username"] = user["name"]
                return redirect("/menu")
            elif not user:
                error = "User does not exist. Please register."
            else:
                error = "Invalid username or password."

        elif mode == "register":
            confirm_password = request.form["confirm_password"]

            if password != confirm_password:
                error = "Passwords do not match"
            else:
                success = create_user(username, password)
                if success:
                    return redirect(url_for("auth.auth", mode="login"))
                else:
                    error = "Username already exists"

    return render_template("login.html", mode=mode, error=error)
