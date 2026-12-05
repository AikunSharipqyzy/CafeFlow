from flask import redirect, url_for
from flask_admin import Admin, AdminIndexView, BaseView, expose
from flask_admin.contrib.sqla import ModelView
from flask_admin.theme import Bootstrap4Theme
from flask_login import current_user, logout_user
from wtforms import PasswordField

from .extensions import db
from .models.dish import Dish, DishCategory
from .models.inventory import Ingredient
from .models.order import Regulation
from .models.user import Employee, User, UserRole
from .utils import CKTextAreaField, MyImage, hash_password


def _format_tenge(view, context, model, name):
    value = getattr(model, name, None)
    if value is None:
        return "0 ₸"
    return f"{value:,.0f}".replace(",", " ") + " ₸"


class AuthenticatedView(ModelView):
    def is_accessible(self) -> bool:
        return current_user.is_authenticated and current_user.user_role == UserRole.ADMIN

    def inaccessible_callback(self, name, **kwargs):
        return redirect(url_for("auth.login_user"))


class DishView(AuthenticatedView):
    column_list = ["name", "price", "is_active"]
    can_view_details = True
    column_searchable_list = ["name"]
    column_labels = {
        "name": "Название",
        "description": "Описание",
        "price": "Цена",
        "is_active": "Активно",
        "image": "Изображение",
        "unit": "Единица измерения",
        "dishCategory": "Категория",
    }
    column_formatters = {
        "price": _format_tenge,
    }
    form_columns = (
        "name",
        "description",
        "price",
        "is_active",
        "image",
        "unit",
        "dishCategory",
    )
    extra_js = [
        "//cdn.ckeditor.com/ckeditor5/41.0.0/classic/ckeditor.js",
        "/static/js/admin_ckeditor5_init.js",
    ]
    form_overrides = {
        "description": CKTextAreaField,
        "image": MyImage,
    }


class IngredientView(AuthenticatedView):
    column_list = ["name", "cost", "is_active"]
    can_view_details = True
    column_labels = {
        "name": "Наименование",
        "description": "Описание",
        "cost": "Цена закупки",
        "is_active": "Активен",
        "unit": "Единица измерения",
    }
    column_formatters = {
        "cost": _format_tenge,
    }
    form_columns = (
        "name",
        "description",
        "cost",
        "is_active",
        "unit",
    )
    extra_js = [
        "//cdn.ckeditor.com/ckeditor5/41.0.0/classic/ckeditor.js",
        "/static/js/admin_ckeditor5_init.js",
    ]
    form_overrides = {
        "description": CKTextAreaField,
    }


class DishCategoryView(AuthenticatedView):
    can_view_details = True
    column_list = ["name", "dishes"]
    column_searchable_list = ["name"]
    column_filters = ["name"]
    column_labels = {
        "name": "Название категории",
        "dishes": "Блюда",
    }


class RegulationView(AuthenticatedView):
    can_view_details = True


class UserView(AuthenticatedView):
    form_extra_fields = {
        "password": PasswordField("Пароль"),
    }

    def on_model_change(self, form, model, is_created):
        if form.password.data:
            model.password = hash_password(form.password.data)


class EmployeeView(AuthenticatedView):
    column_list = ["fullname", "email", "employee_role", "active"]
    can_view_details = True
    column_searchable_list = ["fullname"]
    column_filters = ["employee_role"]
    column_labels = {
        "fullname": "ФИО",
        "email": "Email",
        "employee_role": "Должность",
        "active": "Активен",
    }
    form_extra_fields = {
        "password": PasswordField("Пароль"),
    }
    form_excluded_columns = ["order_logs", "joined_date"]

    form_overrides = {
        "avatar": MyImage,
    }

    def on_model_change(self, form, model, is_created):
        if form.password.data:
            model.password = hash_password(form.password.data)


class MyLogoutView(BaseView):
    @expose("/")
    def index(self) -> str:
        logout_user()
        return redirect("/admin")

    def is_accessible(self) -> bool:
        return current_user.is_authenticated


class MyAdminIndexView(AdminIndexView):
    @expose("/")
    def index(self) -> str:
        return self.render("admin/index.html")


admin = Admin(
    name="Администрирование кафе",
    theme=Bootstrap4Theme(),
    index_view=MyAdminIndexView(),
)


def init_admin(app):
    admin.add_view(DishView(Dish, db.session, name="Блюда"))
    admin.add_view(UserView(User, db.session, name="Клиенты"))
    admin.add_view(EmployeeView(Employee, db.session, name="Сотрудники"))
    admin.add_view(DishCategoryView(DishCategory, db.session, name="Категории блюд"))
    admin.add_view(IngredientView(Ingredient, db.session, name="Ингредиенты"))
    admin.add_view(RegulationView(Regulation, db.session, name="Регламенты"))
    admin.add_view(MyLogoutView(name="Выйти"))
    admin.init_app(app)