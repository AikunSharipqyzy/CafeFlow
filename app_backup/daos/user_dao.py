from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db
from app.models.user import Customer, User
from app.utils import hash_password


def add_customer(fullname, username, password, **kwargs):
    hashed_password = hash_password(password)
    customer = Customer(
        fullname=fullname.strip(),
        username=username.strip(),
        password=hashed_password,
        phone=kwargs.get("phone"),
    )

    db.session.add(customer)
    try:
        db.session.commit()
        return customer
    except SQLAlchemyError:
        db.session.rollback()
        raise


def auth_user(username, password, role=None):
    if not username or not password:
        return None

    hashed_password = hash_password(password)
    query = User.query.filter(
        User.username == username.strip(),
        User.password == hashed_password,
    )

    if role is not None:
        query = query.filter(User.user_role == role)

    return query.first()


def get_user_by_id(user_id):
    return db.session.get(User, user_id)


def get_customer_by_id(customer_id):
    return db.session.get(Customer, customer_id)


def update_customer_info(customer_id, **kwargs):
    customer = get_customer_by_id(customer_id)

    if not customer:
        raise ValueError("Клиент не найден.")

    if "fullname" in kwargs and kwargs["fullname"] is not None:
        customer.fullname = kwargs["fullname"].strip()
    if "phone" in kwargs:
        customer.phone = kwargs.get("phone")
    if "address" in kwargs:
        customer.address = kwargs.get("address")
    if "email" in kwargs:
        customer.email = kwargs.get("email")
    if "dob" in kwargs:
        customer.dob = kwargs.get("dob")
    if "gender" in kwargs:
        customer.gender = kwargs.get("gender")

    try:
        db.session.commit()
        return customer
    except Exception:
        db.session.rollback()
        raise