from sqlalchemy import Date, cast, extract, func

from app.extensions import db
from app.models.dish import CategoryGroup, Dish, DishCategory
from app.models.order import Order, OrderDetails


def load_dish_categories():
    return DishCategory.query.all()


def load_dishes(dish_cate=None):
    query = Dish.query

    if dish_cate:
        query = query.filter(Dish.dishCategory_id == dish_cate)

    return query.all()


def get_dish_by_id(id):
    return Dish.query.get(id)


def get_dish_category_by_id(id):
    return DishCategory.query.get(id)


def load_category_groups():
    return CategoryGroup.query.all()


def count_dishes(dishes):
    total = 0
    for item in dishes or []:
        total += int(item.get("quantity") or 0)
    return total


def dish_stat_by_day(from_date=None, to_date=None):
    query = (
        db.session.query(
            Dish.name,
            func.sum(OrderDetails.quantity * OrderDetails.unit_price),
            func.sum(OrderDetails.quantity),
        )
        .join(OrderDetails, OrderDetails.dish_id == Dish.id, isouter=True)
        .join(Order, Order.id == OrderDetails.order_id)
        .group_by(Dish.name)
    )

    if from_date:
        query = query.filter(Order.created_date >= from_date)

    if to_date:
        query = query.filter(cast(Order.created_date, Date) <= to_date)

    return query.all()


def dish_stats_by_month(month, year):
    return (
        db.session.query(Dish.name, func.sum(OrderDetails.quantity))
        .join(OrderDetails, OrderDetails.dish_id == Dish.id, isouter=True)
        .join(Order, Order.id == OrderDetails.order_id)
        .filter(
            extract("month", Order.created_date) == month,
            extract("year", Order.created_date) == year,
        )
        .group_by(Dish.name)
        .all()
    )


def dish_count_by_month(month, year):
    return (
        db.session.query(func.sum(OrderDetails.quantity))
        .join(Order, Order.id == OrderDetails.order_id)
        .filter(
            extract("month", Order.created_date) == month,
            extract("year", Order.created_date) == year,
        )
        .scalar()
        or 0
    )