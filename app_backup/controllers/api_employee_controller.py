from datetime import date
import json

from flask import Blueprint, flash, jsonify, redirect, request, session, url_for
from flask_login import current_user, login_required

from app import redis_client
from app.daos.dish_dao import count_dishes
from app.daos.inventory_dao import add_note
from app.daos.order_dao import (
    add_offline_order,
    cancel_order_status,
    get_offline_order_by_id,
    get_order_by_id,
    get_value,
    next_order_status,
    update_offline_order,
)
from app.daos.payment_dao import KaspiStrategy, process_order_payment
from app.decorators import (
    cashier_required,
    employee_required,
    manager_required,
    waiter_required,
)
from app.models.order import OrderStatus, OrderType, RegulationKey
from app.utils import get_total_session

api_employee = Blueprint("api_employee", __name__)


@api_employee.route("/complete", methods=["POST"])
@login_required
@waiter_required
def complete():
    data = request.get_json(silent=True) or {}
    table = data.get("table")
    note = data.get("note", "")
    draft = data.get("draft")

    total_stats = get_total_session(cart=draft)
    total_quantity = total_stats["total_quantity"]

    max_quantity = int(get_value(key=RegulationKey.MAX_QUANTITY))

    if total_quantity > max_quantity:
        return jsonify({
            "code": 400,
            "message": "Превышено максимально допустимое количество позиций в заказе",
        })

    try:
        if not draft:
            return jsonify({"code": 400, "message": "Список позиций пуст"})

        add_offline_order(draft, note=note, table=table)
    except Exception as ex:
        print(str(ex))
        return jsonify({"code": 400})

    return jsonify({"code": 200})


@api_employee.route("/orders/<int:id>/update", methods=["PUT"])
@login_required
@employee_required
def update_order(id):
    order = get_order_by_id(id=id)

    if not order or not order.is_editable:
        return jsonify({"code": 400})

    data = request.get_json(silent=True) or {}
    note = data.get("note", "")
    table = data.get("table")
    items = data.get("items")

    total_quantity = count_dishes(items)

    max_quantity = int(get_value(key=RegulationKey.MAX_QUANTITY))

    if total_quantity > max_quantity:
        return jsonify({
            "code": 400,
            "message": "Превышено максимально допустимое количество позиций в заказе",
        })

    if order.order_type.name == OrderType.OFFLINE and table is None:
        return jsonify({
            "code": 400,
            "message": "Не указан номер столика",
        })

    try:
        update_offline_order(order=order, items=items, note=note, table=table)

    except Exception as ex:
        print(str(ex))
        return jsonify({"code": 400})

    return jsonify({"code": 200})


@api_employee.route("/orders/<int:id>/next", methods=["PUT"])
@login_required
@employee_required
def next_status(id):
    order = get_order_by_id(id=id)

    if order and order.status.name == OrderStatus.READY_TO_PAY:
        if not (current_user.is_cashier or current_user.is_manager):
            return jsonify({"code": 403})

    try:
        next_order_status(order=order)

    except Exception as ex:
        print(str(ex))
        return jsonify({"code": 400})

    return jsonify({"code": 200})


@api_employee.route("/orders/<int:id>/cancel", methods=["PUT"])
@login_required
@manager_required
def cancel_order(id):
    order = get_order_by_id(id=id)

    if not current_user.is_manager:
        return jsonify({"code": 403})

    if not order or order.status in [OrderStatus.COMPLETED, OrderStatus.CANCELED]:
        return jsonify({"code": 400})

    try:
        cancel_order_status(order=order)
    except Exception as ex:
        print(str(ex))
        return jsonify({"code": 400})

    return jsonify({"code": 200})


@api_employee.route("/goods-receipt/add", methods=["POST"])
@login_required
@waiter_required
def add_to_note():
    data = request.get_json(silent=True) or {}
    item_id = str(data.get("id"))
    name = data.get("name")
    unit = data.get("unit")
    cost = data.get("cost")
    quantity = int(data.get("quantity", 0))
    note = session.get("note") or {}

    if item_id in note:
        note[item_id]["quantity"] += quantity
    else:
        note[item_id] = {
            "id": item_id,
            "name": name,
            "cost": cost,
            "unit": unit,
            "quantity": quantity,
        }

    session["note"] = note
    session.modified = True

    return jsonify({"code": 200})


@api_employee.route("/goods-receipt/delete/<id>", methods=["DELETE"])
@login_required
@waiter_required
def delete_from_note(id):
    note = session.get("note")

    if note and id in note:
        del note[id]
        session["note"] = note
        session.modified = True

    return jsonify({"code": 200})


@api_employee.route("/goods-receipt/save", methods=["POST"])
@login_required
@waiter_required
def save_note():
    try:
        add_note(session.get("note"))
        session.pop("note", None)
        session.modified = True

    except Exception as ex:
        print(str(ex))
        return jsonify({"code": 400})

    return jsonify({"code": 200})


@api_employee.route("/report-inventory/add", methods=["POST"])
@login_required
@waiter_required
def add_to_report():
    data = request.get_json(silent=True) or {}
    item_id = str(data.get("id"))
    name = data.get("name")
    unit = data.get("unit")
    cost = data.get("cost")
    quantity = float(data.get("quantity", 0))

    today = date.today().isoformat()
    key = f"inventory_report:{today}:{current_user.id}"

    report = redis_client.hget(key, item_id)

    if report:
        obj = json.loads(report)
        obj["quantity"] = quantity
    else:
        obj = {
            "id": int(item_id),
            "name": name,
            "unit": unit,
            "cost": cost,
            "quantity": quantity,
        }

    redis_client.hset(key, item_id, json.dumps(obj))

    return jsonify({"code": 200})


@api_employee.route("/report-inventory/<id>/delete", methods=["DELETE"])
@login_required
@waiter_required
def delete_from_report(id):
    today = date.today().isoformat()
    key = f"inventory_report:{today}:{current_user.id}"

    redis_client.hdel(key, str(id))

    return jsonify({"code": 200})


@api_employee.route("/orders/<order_id>/payment/create", methods=["GET"])
@login_required
@cashier_required
def create_offline_payment(order_id):
    order = get_offline_order_by_id(order_id)

    if not order:
        flash("Заказ не найден", "danger")
        return redirect(url_for("employee_web.dashboard"))

    if order.status != OrderStatus.READY_TO_PAY:
        flash("Этот заказ нельзя оплатить в текущем статусе", "warning")
        return redirect(url_for("employee_web.dashboard"))

    strategy = KaspiStrategy()

    try:
        payment = process_order_payment(order, strategy)

        if payment.pay_url:
            return redirect(payment.pay_url)

    except Exception as e:
        print(e)
        flash("Ошибка подключения к платёжному шлюзу Kaspi.", "danger")

    return redirect(url_for("employee_web.dashboard"))