from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from flask_login import current_user, login_required

from app import db, get_total_session, get_value
from app.daos.order_dao import (
    get_offline_order_by_id,
    get_online_order_by_id,
    get_online_order_by_status,
    update_online_order,
)
from app.daos.payment_dao import get_payment_by_id_and_method_and_status
from app.daos.user_dao import update_customer_info
from app.decorators import customer_required
from app.forms import CustomerEditForm, OrderForm
from app.models import (
    KaspiPayment,
    OrderStatus,
    OrderType,
    PaymentMethod,
    PaymentStatus,
)

customer = Blueprint("customer", __name__)


@customer.route("/info")
@login_required
@customer_required
def info():
    return render_template("customer/info.html")


@customer.route("/checkout/<order_id>", methods=["GET"])
@login_required
@customer_required
def checkout(order_id):
    order = get_online_order_by_id(id=order_id, customer_id=current_user.id)

    if not order or order.status != OrderStatus.UNPAID:
        flash("Некорректный заказ.", "warning")
        return redirect(url_for("customer.cart"))

    return render_template("customer/checkout.html", order=order)


@customer.route("/cart", methods=["GET", "POST"])
@login_required
@customer_required
def cart():
    form = OrderForm()

    cart_items = session.get("cart") or {}

    if form.validate_on_submit():
        total_stats = get_total_session(cart=cart_items)
        total_quantity = total_stats["total_quantity"]

        max_quantity = int(get_value(key="MAX_QUANTITY"))

        if total_quantity > max_quantity:
            flash(f"В корзине превышен лимит — не более {max_quantity} позиций!", "danger")
            return render_template("customer/cart.html", form=form)

        try:
            order_id = update_online_order(
                cart=cart_items,
                customer_id=current_user.id,
                address=form.address.data,
                note=form.note.data,
            )
            return redirect(url_for("customer.checkout", order_id=order_id))
        except Exception as e:
            print(e)
            flash("Ошибка системы, попробуйте снова.", "danger")

    if request.method == "GET":
        order = get_online_order_by_status(
            status=OrderStatus.UNPAID,
            customer_id=current_user.id,
        )

        if order:
            if not form.address.data:
                form.address.data = order.customer_address
            if not form.note.data:
                form.note.data = order.note

    return render_template("customer/cart.html", form=form)


@customer.route("/info/edit", methods=["GET", "POST"])
@login_required
@customer_required
def edit_info():
    form = CustomerEditForm(obj=current_user)
    form.user_id.data = current_user.id
    err_msg = ""
    if form.validate_on_submit():
        try:
            update_customer_info(
                customer_id=current_user.id,
                fullname=form.fullname.data,
                phone=form.phone.data,
                address=form.address.data,
                email=form.email.data,
                dob=form.dob.data,
                gender=form.gender.data or None,
            )
            flash("Данные профиля успешно обновлены!", "success")
            return redirect(url_for("customer.info"))
        except Exception as ex:
            err_msg = "Ошибка системы: " + str(ex)
            flash(err_msg, "danger")

    return render_template("customer/edit-info.html", form=form, err_msg=err_msg)


@customer.route("/payment/kaspi-return", methods=["GET"])
@login_required
@customer_required
def kaspi_return():
    result_code = request.args.get("resultCode")
    kaspi_order_id = request.args.get("orderId", "")
    message = request.args.get("message", "")

    if not kaspi_order_id:
        return "Не указан идентификатор заказа", 400

    order_id = kaspi_order_id.split("_")[0]

    order = get_online_order_by_id(id=order_id, customer_id=current_user.id)

    if not order:
        order = get_offline_order_by_id(id=order_id)

    if not order:
        return "Заказ не найден", 404

    current_payment = get_payment_by_id_and_method_and_status(
        order_id,
        PaymentMethod.KASPI,
        PaymentStatus.PENDING,
    )

    try:
        if result_code == "0":
            if current_payment:
                current_payment.status = PaymentStatus.SUCCESS

            if order.order_type == OrderType.ONLINE:
                order.status = OrderStatus.PENDING
                db.session.commit()
                session.pop("cart", None)
                session.modified = True
                return render_template("customer/payment-success.html", order=order)

            if order.order_type == OrderType.OFFLINE:
                order.status = OrderStatus.COMPLETED
                db.session.commit()
                return render_template("customer/payment-success.html", order=order)

        if current_payment:
            current_payment.status = PaymentStatus.FAILED

        db.session.commit()
    except Exception as ex:
        db.session.rollback()
        print(ex)
        flash("Ошибка обработки результата оплаты.", "danger")
        return redirect(url_for("customer.checkout", order_id=order_id))

    flash(f"Платёж не выполнен: {message}", "danger")

    if order.order_type == OrderType.ONLINE:
        return redirect(url_for("customer.checkout", order_id=order_id))
    if order.order_type == OrderType.OFFLINE:
        return redirect(url_for("employee_web.order_detail", id=order_id))

    return redirect(url_for("customer.checkout", order_id=order_id))