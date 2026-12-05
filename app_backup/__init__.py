import os

import cloudinary
from dotenv import load_dotenv
from flask import Flask, session

from .admin import init_admin
from .extensions import db, login, redis_client  # noqa: F401

load_dotenv()


def create_app():
    app = Flask(__name__)

    app.secret_key = os.getenv("SECRET_KEY")
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["PAGE_SIZE"] = 3

    app.config["KASPI_MERCHANT_ID"] = os.getenv("KASPI_MERCHANT_ID")
    app.config["KASPI_API_KEY"] = os.getenv("KASPI_API_KEY")
    app.config["KASPI_SECRET_KEY"] = os.getenv("KASPI_SECRET_KEY")
    app.config["KASPI_ENDPOINT"] = os.getenv("KASPI_ENDPOINT")
    app.config["KASPI_REDIRECT_URL"] = os.getenv("KASPI_REDIRECT_URL")
    app.config["KASPI_WEBHOOK_URL"] = os.getenv("KASPI_WEBHOOK_URL")

    login.init_app(app)
    db.init_app(app)
    init_admin(app)

    from app import models  # noqa: F401
    from .daos.dish_dao import load_category_groups, load_dish_categories
    from .daos.order_dao import get_value
    from .models.order import RegulationKey
    from .utils import get_total_session

    @app.context_processor
    def common_attributes():
        return {
            "dish_categories": load_dish_categories(),
            "category_groups": load_category_groups(),
            "cart_stats": get_total_session(session.get("cart")),
            "service_fee": float(get_value(key=RegulationKey.SERVICE_FEE_PERCENT)),
            "min_ingredient": int(get_value(key=RegulationKey.MIN_INGREDIENT)),
        }

    from .controllers.api_customer_controller import api_customer
    from .controllers.api_employee_controller import api_employee
    from .controllers.auth_controller import auth
    from .controllers.customer_controller import customer
    from .controllers.employee_controller import employee
    from .controllers.main_controller import main
    from .controllers.manager_controller import manager
    from .controllers.waiter_controller import waiter

    app.register_blueprint(auth, url_prefix="/auth")
    app.register_blueprint(api_customer, url_prefix="/api/customer")
    app.register_blueprint(api_employee, url_prefix="/api/employee")
    app.register_blueprint(customer, url_prefix="/customer")
    app.register_blueprint(employee, url_prefix="/employee")
    app.register_blueprint(main)
    app.register_blueprint(waiter, url_prefix="/waiter")
    app.register_blueprint(manager, url_prefix="/manager")

    if os.getenv("CLOUDINARY_URL"):
        cloudinary.config(cloudinary_url=os.getenv("CLOUDINARY_URL"), secure=True)

    return app