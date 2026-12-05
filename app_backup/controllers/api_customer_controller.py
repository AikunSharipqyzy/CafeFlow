from flask import Blueprint, flash, jsonify, redirect, request, session, url_for
from flask_login import current_user, login_required

from app.daos.order_dao import add_online_order, get_online_order_by_id, get_value
from app.daos.payment_dao import KaspiStrategy, process_order_payment
from app.decorators import customer_required
from app.models.order import OrderStatus, RegulationKey
from app.utils import get_total_session

api_customer = Blueprint("api_customer", __name__)


@api_customer.route("/cart/add", methods=["POST"])
@login_required
@customer_required
def add_cart():
    data = request.get_json(silent=True) or {}
    dish_id = str(data.get("id", "")).strip()
    if not dish_id:
        return jsonify({"code": 400, "message": "Не указан ID позиции"}), 400

    name = data.get("name")
    price = data.get("price", 0)
    image = data.get("image")

    cart = session.get("cart") or {}

    if dish_id in cart:
        cart[dish_id]["quantity"] += 1
    else:
        cart[dish_id] = {
            "id": dish_id,
            "name": name,
            "price": price,
            "image": image,
            "quantity": 1,
        }

    session["cart"] = cart
    session.modified = True

    return jsonify(get_total_session(cart=cart))


@api_customer.route("/pay", methods=["POST"])
@login_required
@customer_required
def pay_cart():
    data = request.get_json(silent=True) or {}
    address = data.get("address")
    order_note = data.get("orderNote", "")
    cart = session.get("cart")

    if not cart:
        return jsonify({"code": 400, "message": "Корзина пуста"}), 400

    total_stats = get_total_session(cart=cart)
    total_quantity = total_stats["total_quantity"]

    max_quantity = int(get_value(key=RegulationKey.MAX_QUANTITY))

    if total_quantity > max_quantity:
        return jsonify({
            "code": 400,
            "message": "Превышено максимально допустимое количество позиций в заказе",
        }), 400

    try:
        add_online_order(cart, address=address, note=order_note)
        session.pop("cart", None)
        session.modified = True
    except Exception as ex:
        print(str(ex))
        return jsonify({"code": 400, "message": "Не удалось оформить заказ"}), 400

    return jsonify({"code": 200})


@api_customer.route("/cart/update/<dish_id>", methods=["PUT"])
@login_required
@customer_required
def update_cart(dish_id):
    cart = session.get("cart") or {}

    if dish_id in cart:
        cart[dish_id]["quantity"] += 1
        session["cart"] = cart
        session.modified = True

    return jsonify(get_total_session(cart=cart))


@api_customer.route("/cart/delete/<dish_id>", methods=["DELETE"])
@login_required
@customer_required
def delete_cart(dish_id):
    cart = session.get("cart") or {}

    if dish_id in cart:
        del cart[dish_id]
        session["cart"] = cart
        session.modified = True

    return jsonify(get_total_session(cart=cart))


@api_customer.route("/<order_id>/payment/create", methods=["GET"])
@login_required
@customer_required
def create_payment(order_id):
    order = get_online_order_by_id(id=order_id, customer_id=current_user.id)

    if not order:
        flash("Заказ не найден", "danger")
        return redirect(url_for("main.menu"))

    if order.status != OrderStatus.UNPAID:
        flash("Заказ уже оплачен", "danger")
        return redirect(url_for("customer.cart"))

    strategy = KaspiStrategy()

    try:
        payment = process_order_payment(order, strategy)

        if payment and payment.pay_url:
            return redirect(payment.pay_url)

        flash("Не удалось получить ссылку на оплату Kaspi.", "warning")
    except Exception as e:
        print(e)
        flash("Ошибка подключения к платёжному шлюзу Kaspi.", "danger")

    return redirect(url_for("customer.checkout", order_id=order.id))