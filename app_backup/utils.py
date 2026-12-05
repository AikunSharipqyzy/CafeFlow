import hashlib
import hmac

import cloudinary.uploader
from flask import request
from flask_admin.form import FileUploadField
from wtforms import TextAreaField
from wtforms.widgets import TextArea


class CKTextAreaWidget(TextArea):
    def __call__(self, field, **kwargs):
        if kwargs.get("class"):
            kwargs["class"] += " ckeditor"
        else:
            kwargs.setdefault("class", "ckeditor")
        return super(CKTextAreaWidget, self).__call__(field, **kwargs)


class CKTextAreaField(TextAreaField):
    widget = CKTextAreaWidget()


class MyImage(FileUploadField):
    def populate_obj(self, obj, name):
        file = request.files.get(name)
        if file and file.filename:
            res = cloudinary.uploader.upload(file)
            setattr(obj, name, res["secure_url"])


def get_total_session(cart):
    total_quantity, total_amount = 0, 0

    if cart:
        for item in cart.values():
            quantity = int(item.get("quantity", 0))
            price = float(item.get("price", 0))
            total_quantity += quantity
            total_amount += quantity * price

    return {
        "total_quantity": total_quantity,
        "total_amount": total_amount,
    }


def hash_password(raw_password: str) -> str:
    value = (raw_password or "").strip()
    return hashlib.md5(value.encode("utf-8")).hexdigest()


def kaspi_sign(secret_key: str, raw_payload: str) -> str:
    key = (secret_key or "").encode("utf-8")
    payload = (raw_payload or "").encode("utf-8")
    return hmac.new(key, payload, hashlib.sha256).hexdigest()