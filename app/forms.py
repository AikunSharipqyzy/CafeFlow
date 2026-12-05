import re

from wtforms.fields.choices import SelectField
from wtforms.fields.simple import TextAreaField
from wtforms.validators import ValidationError, InputRequired, length, DataRequired, EqualTo, Email, Optional, Length

from app.models.user import User, Employee, Waiter, Manager, Cashier, Gender
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, DateField, HiddenField


def unique_email(form, field):
    query = User.query.filter(User.email == field.data)

    user_id_field = getattr(form, "user_id", None)
    if user_id_field is not None and user_id_field.data:
        query = query.filter(User.id != user_id_field.data)

    if query.first():
        raise ValidationError('Email уже существует.')


# def unique_identity_card(form, field):
#     if Employee.query.filter(Employee.identity_card == field.data, Employee.id != form.user_id.data).first():
#         raise ValidationError('Номер удостоверения личности уже существует.')


def unique_phone(form, field):
    query = User.query.filter(User.phone == field.data)
    user_id_field = getattr(form, "user_id", None)
    if user_id_field is not None and user_id_field.data:
        query = query.filter(User.id != user_id_field.data)
    if query.first():
        raise ValidationError('Номер телефона уже существует.')


def unique_username(form, field):
    query = User.query.filter(User.username == field.data)

    user_id_field = getattr(form, "user_id", None)
    if user_id_field is not None and user_id_field.data:
        query = query.filter(User.id != user_id_field.data)

    if query.first():
        raise ValidationError('Логин уже существует.')


# def unique_driver_license(form, field):
#     if Waiter.query.filter(Waiter.driver_license == field.data, Waiter.id != form.user_id.data).first():
#         raise ValidationError('Номер водительского удостоверения уже существует.')
#
#
# def unique_graduation_certificate(form, field):
#     if Manager.query.filter_by(Manager.graduation_certificate == field.data, User.id != form.user_id.data).first():
#         raise ValidationError('Код диплома об окончании уже существует.')


class LoginForm(FlaskForm):
    username = StringField('Логин', validators=[InputRequired(), length(min=4, max=20)])
    password = PasswordField('Пароль', validators=[InputRequired()])
    submit = SubmitField('Войти')


class RegisterForm(FlaskForm):
    fullname = StringField('ФИО', validators=[InputRequired()])
    username = StringField('Логин', validators=[InputRequired(), length(min=4, max=20), unique_username])
    phone = StringField('Номер телефона', validators=[InputRequired(), length(min=10, max=10), unique_phone])
    password = PasswordField('Пароль', validators=[InputRequired(), length(min=4, max=20)])
    confirm = PasswordField('Подтверждение пароля',
                            validators=[InputRequired(), EqualTo('password', message='Пароли не совпадают.')])
    submit = SubmitField('Зарегистрироваться')


class CustomerRegisterForm(RegisterForm):
    pass

# class ChangePasswordForm(FlaskForm):
#     old_password = PasswordField('Старый пароль', validators=[DataRequired()])
#     new_password = PasswordField('Новый пароль', validators=[DataRequired()])
#     confirm_password = PasswordField('Подтвердите новый пароль', validators=[DataRequired(), EqualTo('new_password',
#                                                                                               message='Пароли не совпадают.')])
#     submit = SubmitField('Сменить пароль')
#
#     def validate_new_password(self, field):
#         password = field.data
#         if len(password) < 8:
#             raise ValidationError('Пароль должен содержать не менее 8 символов.')
#         if not re.search(r'[a-z]', password):
#             raise ValidationError('Пароль должен содержать хотя бы одну строчную букву.')
#         if not re.search(r'[A-Z]', password):
#             raise ValidationError('Пароль должен содержать хотя бы одну заглавную букву.')
#         if not re.search(r'[0-9]', password):
#             raise ValidationError('Пароль должен содержать хотя бы одну цифру.')
#         if not re.search(r'[\W_]', password):
#             raise ValidationError('Пароль должен содержать хотя бы один специальный символ.')


# class EmployeeRegisterForm(RegisterForm):
#     email = StringField('Email', validators=[InputRequired(), unique_email])
#     dob = DateField('Дата рождения', validators=[DataRequired()], format="%Y-%m-%d")
#     avatar = StringField('Аватар')
#     gender = StringField('Пол')
#     address = StringField('Адрес')
#     identity_card = StringField('Удостоверение личности', validators=[InputRequired(), unique_identity_card])
#
#
# class WaiterRegisterForm(EmployeeRegisterForm):
#     driver_license = StringField('Водительское удостоверение', validators=[InputRequired(), unique_driver_license])
#
#
# class ManagerRegisterForm(EmployeeRegisterForm):
#     graduation_certificates = StringField('Диплом об окончании',
#                                           validators=[InputRequired(), unique_graduation_certificate])


class EditForm(FlaskForm):
    user_id = HiddenField()
    fullname = StringField('ФИО', validators=[DataRequired()])
    phone = StringField('Номер телефона', validators=[DataRequired(), unique_phone])
    dob = DateField('Дата рождения', validators=[Optional()], format="%Y-%m-%d")
    email = StringField('Email', validators=[Optional(), Email(), unique_email])
    gender = SelectField('Пол', choices=[('', 'Выберите пол')] + [(g.name, g.value) for g in Gender],
                         validators=[Optional()])
    address = StringField('Адрес', validators=[Optional()])
    submit = SubmitField('Сохранить изменения')


class CustomerEditForm(EditForm):
    pass


# class ChangeAvatarForm(FlaskForm):
#     avatar = StringField('Аватар', validators=[DataRequired()])
#     submit = SubmitField('Сохранить фото')


# class EmployeeEditForm(EditForm):
#     identity_card = StringField('Удостоверение личности', validators=[DataRequired(), unique_identity_card])
#     submit = SubmitField('Сохранить изменения')
#
#
# class WaiterEditForm(EmployeeEditForm):
#     driver_license = StringField('Водительское удостоверение', validators=[DataRequired(), unique_driver_license])


class OrderForm(FlaskForm):
    address = StringField('Адрес доставки', validators=[DataRequired(message="Пожалуйста, введите адрес доставки.")])
    note = TextAreaField('Комментарий к заказу', validators=[Length(max=200, message="Комментарий не должен превышать 200 символов.")])
    submit = SubmitField('Оплатить')