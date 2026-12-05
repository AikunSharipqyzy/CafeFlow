from datetime import datetime
import uuid
import requests
from flask import current_app, url_for
from app import db
from app.daos.order_dao import get_value
from app.models.order import RegulationKey
from app.models.payment import Payment, PaymentMethod, PaymentStatus
from app.utils import momo_sign


class KaspiPayment(Payment):
    """Запись об оплате через Kaspi (при необходимости вынесите в app/models/payment.py)."""

    __tablename__ = "kaspi_payments"
    __mapper_args__ = {"polymorphic_identity": PaymentMethod.MOMO if hasattr(PaymentMethod, "MOMO") else "kaspi"}

    id = db.Column(db.Integer, db.ForeignKey("payments.id"), primary_key=True)
    request_id = db.Column(db.String(128), nullable=True)
    pay_url = db.Column(db.Text, nullable=True)


class PaymentStrategy:
    def process(self, order, **kwargs):
        raise NotImplementedError


class KaspiStrategy(PaymentStrategy):
    def process(self, order, **kwargs):
        redirect_url = url_for("customer.kaspi_return", _external=True)
        ipn_url = url_for("customer.kaspi_return", _external=True)

        result = send_kaspi_request(order, redirect_url, ipn_url)

        if result.get("error"):
            raise Exception(f"Ошибка Kaspi: {result.get('error')}")

        service_fee = float(get_value(RegulationKey.SERVICE_FEE_PERCENT) or 0)
        total_with_fee = round(float(order.total_amount) * (1 + service_fee), 2)

        payment = KaspiPayment(
            order_id=order.id,
            amount=total_with_fee,
            status=PaymentStatus.PENDING,
            request_id=result.get("requestId"),
            pay_url=result.get("payUrl"),
        )
        return payment


class CashStrategy(PaymentStrategy):
    def process(self, order, **kwargs):
        service_fee = float(get_value(RegulationKey.SERVICE_FEE_PERCENT) or 0)
        total_with_fee = round(float(order.total_amount) * (1 + service_fee), 2)

        return Payment(
            order_id=order.id,
            method=PaymentMethod.CASH if hasattr(PaymentMethod, "CASH") else "cash",
            amount=total_with_fee,
            status=PaymentStatus.PENDING,
        )


def process_order_payment(order, strategy: PaymentStrategy, **kwargs):
    payment = strategy.process(order, **kwargs)
    if payment is not None:
        db.session.add(payment)
        db.session.commit()
    return payment


def send_kaspi_request(order, return_url, ipn_url):
    cfg = current_app.config

    partner_code = cfg.get("KASPI_PARTNER_CODE") or cfg.get("MOMO_PARTNER_CODE")
    access_key = cfg.get("KASPI_ACCESS_KEY") or cfg.get("MOMO_ACCESS_KEY")
    secret_key = cfg.get("KASPI_SECRET_KEY") or cfg.get("MOMO_SECRET_KEY")
    endpoint = cfg.get("KASPI_ENDPOINT") or cfg.get("MOMO_ENDPOINT")
    request_type = cfg.get("KASPI_REQUEST_TYPE") or cfg.get("MOMO_REQUEST_TYPE", "captureWallet")

    timestamp = int(datetime.now().timestamp())
    kaspi_order_id = f"{order.id}_{timestamp}"
    request_id = str(uuid.uuid4())

    service_fee = float(get_value(RegulationKey.SERVICE_FEE_PERCENT) or 0)
    amount = str(int(round(float(order.total_amount) * (1 + service_fee))))
    order_info = f"Оплата заказа #{order.id} через Kaspi"
    extra_data = ""

    raw_signature = (
        f"accessKey={access_key}"
        f"&amount={amount}"
        f"&extraData={extra_data}"
        f"&ipnUrl={ipn_url}"
        f"&orderId={kaspi_order_id}"
        f"&orderInfo={order_info}"
        f"&partnerCode={partner_code}"
        f"&redirectUrl={return_url}"
        f"&requestId={request_id}"
        f"&requestType={request_type}"
    )

    signature = momo_sign(secret_key, raw_signature)

    payload = {
        "partnerCode": partner_code,
        "partnerName": "CAFE",
        "storeId": "CAFERestaurant",
        "requestId": request_id,
        "amount": amount,
        "orderId": kaspi_order_id,
        "orderInfo": order_info,
        "redirectUrl": return_url,
        "ipnUrl": ipn_url,
        "lang": "ru",
        "extraData": extra_data,
        "requestType": request_type,
        "signature": signature,
    }

    try:
        response = requests.post(endpoint, json=payload, timeout=20)
        res_json = response.json()

        if res_json.get("resultCode") == 0:
            return {
                "payUrl": res_json.get("payUrl"),
                "requestId": request_id,
                "error": None,
            }
        return {
            "payUrl": None,
            "error": res_json.get("message") or "Неизвестная ошибка Kaspi",
        }
    except Exception as e:
        return {"payUrl": None, "error": str(e)}


def get_payment_by_id_and_method_and_status(id, method, status):
    return Payment.query.filter(
        Payment.order_id.__eq__(id),
        Payment.method.__eq__(method),
        Payment.status.__eq__(status),
    ).first()