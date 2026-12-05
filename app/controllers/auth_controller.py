from flask import Blueprint, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user

from app.daos.user_dao import add_customer, auth_user, get_user_by_id
from app.extensions import login
from app.forms import CustomerRegisterForm, LoginForm

auth = Blueprint("auth", __name__)


@auth.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.menu"))

    form = CustomerRegisterForm()
    err_msg = ""

    if form.validate_on_submit():
        fullname = form.fullname.data
        username = form.username.data
        password = form.password.data
        phone = form.phone.data

        try:
            add_customer(
                fullname=fullname,
                username=username,
                password=password,
                phone=phone,
            )
            return redirect(url_for("auth.signin"))
        except Exception as ex:
            err_msg = "Ошибка системы: " + str(ex)

    return render_template("auth/register.html", form=form, err_msg=err_msg)


@auth.route("/login", methods=["GET", "POST"])
def signin():
    if current_user.is_authenticated:
        return redirect(url_for("main.menu"))

    form = LoginForm()
    err_msg = ""

    if form.validate_on_submit():
        username = form.username.data
        password = form.password.data

        user = auth_user(username=username, password=password)

        if user:
            login_user(user=user)

            if current_user.is_admin:
                return redirect("/admin")

            if current_user.is_employee:
                return redirect(url_for("employee_web.dashboard"))

            next_page = request.args.get("next")
            if next_page and next_page.startswith("/"):
                return redirect(next_page)

            return redirect(url_for(next_page or "main.menu"))

        err_msg = "Неверный логин или пароль"

    return render_template("auth/login.html", form=form, err_msg=err_msg)


@auth.route("/logout")
@login_required
def signout():
    logout_user()
    return redirect(url_for("auth.signin"))


@login.user_loader
def user_load(user_id):
    return get_user_by_id(user_id)


@auth.route("/admin-login", methods=["POST"])
def admin_login_process():
    username = request.form.get("username")
    password = request.form.get("password")

    user = auth_user(username, password)

    if user:
        login_user(user)
        return redirect("/admin")

    return redirect("/admin")