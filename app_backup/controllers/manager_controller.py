from datetime import date, datetime, timedelta

from flask import Blueprint, render_template, request
from flask_login import login_required

from app.daos.dish_dao import dish_count_by_month, dish_stat_by_day, dish_stats_by_month
from app.daos.inventory_dao import get_grn_by_day, get_ingredient_by_id, get_report_by_day
from app.daos.order_dao import count_order_by_time, revenue_by_day, revenue_month_stats
from app.decorators import manager_required

manager = Blueprint("manager", __name__)


@manager.route("/stats_revenue")
@login_required
@manager_required
def stats_revenue():
    option = request.args.get("option", "custom")
    from_date = request.args.get("from_date", date.today())
    to_date = request.args.get("to_date", date.today())
    year = request.args.get("year", datetime.now().year)

    if option == "year":
        stats = revenue_month_stats(year=year)
        from_date = f"{year}-01-01"
        to_date = f"{year}-12-31"
    else:
        option = "custom"
        stats = dish_stat_by_day(from_date=from_date, to_date=to_date)

    order_count = count_order_by_time(from_date=from_date, to_date=to_date)
    revenue = revenue_by_day(from_date=from_date, to_date=to_date)

    return render_template(
        "manager/stats-revenue.html",
        stats=stats,
        order_count=order_count,
        revenue=revenue,
        from_date=from_date,
        to_date=to_date,
        option=option,
        year=year,
    )


@manager.route("/stats-dish")
@login_required
@manager_required
def stats_dish():
    month = request.args.get("month", datetime.now().month)
    year = request.args.get("year", datetime.now().year)

    stats = dish_stats_by_month(month, year)
    dish_count = dish_count_by_month(month, year)

    return render_template(
        "manager/stats-dish.html",
        stats=stats,
        dish_count=dish_count,
        month=month,
        year=year,
    )


@manager.route("/stats_report")
@login_required
@manager_required
def stats_report():
    raw_day = request.args.get("date")

    if raw_day:
        try:
            day = datetime.strptime(raw_day, "%Y-%m-%d").date()
        except ValueError:
            day = date.today() - timedelta(days=1)
    else:
        day = date.today() - timedelta(days=1)

    prev_day = day - timedelta(days=1)

    opening_by_id = get_report_by_day(prev_day)
    closing_by_id = get_report_by_day(day)
    received_by_id = get_grn_by_day(day)

    ingredient_ids = (
        set(closing_by_id.keys()) | set(opening_by_id.keys()) | set(received_by_id.keys())
    )

    rows = []
    for index, ing_id in enumerate(ingredient_ids, start=1):
        ing = get_ingredient_by_id(ing_id)
        if not ing:
            continue

        opening_qty = opening_by_id.get(ing_id, 0.0)
        received_qty = received_by_id.get(ing_id, 0.0)
        closing_qty = closing_by_id.get(ing_id, 0.0)

        issued_qty = opening_qty + received_qty - closing_qty

        rows.append({
            "index": index,
            "id": ing_id,
            "name": ing.name,
            "unit": ing.unit.value,
            "cost": ing.cost,
            "opening_stock": opening_qty,
            "received": received_qty,
            "issued": issued_qty,
            "closing_stock": closing_qty,
        })

    return render_template("manager/stats-report.html", rows=rows, date=day)
