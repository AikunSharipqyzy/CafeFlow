from datetime import datetime
import uuid

from flask import current_app, url_for
import requests

from app.daos.order_dao import get_value
from app.extensions import db
from app.models.order import RegulationKey
from app.models.payment import KaspiPayment, Payment, PaymentStatus


class PaymentStrategy:
    def process(self, order, **kwargs):
        raise NotImplementedError


class KaspiStrategy(PaymentStrategy):
    def process(self, order, **kwargs):
        redirect_url = url_for("customer.kaspi_return", _external=True)
        webhook_url = url_for("customer.kaspi_return", _external=True)

        result = send_kaspi_request(order, redirect_url, webhook_url)

        if result.get("error"):
            raise Exception(f"Ошибка Kaspi: {result.get('error')}")

        service_fee = float(get_value(key=RegulationKey.SERVICE_FEE_PERCENT))
        total_amount = int(round(order.total_amount * (1 + service_fee)))

        return KaspiPayment(
            order_id=order.id,
            amount=total_amount,
            status=PaymentStatus.PENDING,
            request_id=result.get("requestId"),
            pay_url=result.get("payUrl"),
        )


class CashStrategy(PaymentStrategy):
    def process(self, order, **kwargs):
        return None


def process_order_payment(order, strategy: PaymentStrategy, **kwargs):
    payment = strategy.process(order, **kwargs)
    if payment is not None:
        db.session.add(payment)
        db.session.commit()
    return payment


def send_kaspi_request(order, return_url, webhook_url):
    cfg = current_app.config

    merchant_id = cfg.get("KASPI_MERCHANT_ID")
    api_token = cfg.get("KASPI_API_TOKEN") or cfg.get("KASPI_API_KEY")
    endpoint = cfg.get("KASPI_ENDPOINT")

    if not endpoint:
        return {"payUrl": None, "error": "Не задан KASPI_ENDPOINT"}

    timestamp = int(datetime.now().timestamp())
    kaspi_order_id = f"{order.id}_{timestamp}"
    request_id = str(uuid.uuid4())

    service_fee = float(get_value(key=RegulationKey.SERVICE_FEE_PERCENT))
    amount = int(round(order.total_amount * (1 + service_fee)))
    order_info = f"Оплата заказа #{order.id}"

    headers = {
        "Authorization": f"Bearer {api_token}" if api_token else "",
        "Content-Type": "application/json",
    }

    payload = {
        "merchantId": merchant_id,
        "requestId": request_id,
        "orderId": kaspi_order_id,
        "amount": amount,
        "description": order_info,
        "returnUrl": return_url,
        "webhookUrl": webhook_url,
        "lang": "ru",
    }

    try:
        response = requests.post(endpoint, json=payload, headers=headers, timeout=20)
        res_json = response.json()

        pay_url = res_json.get("payUrl") or res_json.get("paymentUrl")
        is_success = (
            res_json.get("resultCode") == 0
            or res_json.get("status") in {"SUCCESS", "CREATED", "PENDING"}
            or bool(pay_url)
        )

        if is_success and pay_url:
            return {
                "payUrl": pay_url,
                "requestId": res_json.get("requestId") or request_id,
                "error": None,
            }

        return {
            "payUrl": None,
            "error": res_json.get("message") or res_json.get("error") or "Не удалось создать платёж Kaspi",
        }
    except Exception as e:
        return {"payUrl": None, "error": str(e)}


def get_payment_by_id_and_method_and_status(id, method, status):
    return (
        Payment.query.filter(
            Payment.order_id == id,
            Payment.method == method,
            Payment.status == status,
        ).first()
    )