import os
from datetime import datetime, timedelta

from sqlalchemy import text, select, func
from sqlalchemy.orm import Session, aliased

from .models import Client, Order, OrderItem, Product, Category


SQL_DIR = os.path.join(os.path.dirname(__file__), "sql")

def load_sql(filename: str) -> str:
    filepath = os.path.join(SQL_DIR, filename)
    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()

def run_sql_file(session: Session, filename: str):
    sql = load_sql(filename)
    return session.execute(text(sql)).all()

def get_client_totals(session: Session):
    stmt = (
        select(
            Client.name,
            func.sum(OrderItem.quantity * OrderItem.price).label("total_spent")
        )
        .join(Order, Order.client_id == Client.id)
        .join(OrderItem, OrderItem.order_id == Order.id)
        .group_by(Client.name)
    )
    return session.execute(stmt).all()

def get_category_children(session: Session):
    child_alias = aliased(Category)
    stmt = (
        select(
            Category.name,
            func.count(child_alias.id).label("children_count")
        )
        .outerjoin(child_alias, child_alias.parent_id == Category.id)
        .group_by(Category.id, Category.name)
    )
    return session.execute(stmt).all()

def get_top5_products(session: Session):
    last_month = datetime.utcnow() - timedelta(days=30)
    ParentCategory = aliased(Category)

    stmt = (
        select(
            Product.name,
            func.coalesce(ParentCategory.name, Category.name).label("root_category"),
            func.sum(OrderItem.quantity).label("items_sold")
        )
        .join(OrderItem, OrderItem.product_id == Product.id)
        .join(Order, OrderItem.order_id == Order.id)
        .join(Category, Product.category_id == Category.id)
        .outerjoin(ParentCategory, Category.parent_id == ParentCategory.id)
        .where(Order.created_at >= last_month)
        .group_by(Product.id, Product.name, func.coalesce(ParentCategory.name, Category.name))
        .order_by(func.sum(OrderItem.quantity).desc())
        .limit(5)
    )
    return session.execute(stmt).all()

def get_client_totals_raw(session: Session):
    return run_sql_file(session, "client_totals_2_1.sql")

def get_category_children_raw(session: Session):
    return run_sql_file(session, "category_children_count_2_2.sql")

def get_top5_products_raw(session: Session):
    return run_sql_file(session, "top5_products_last_month_2_3.sql")

