import os
from sqlalchemy import text
from sqlalchemy.orm import Session

SQL_DIR = os.path.join(os.path.dirname(__file__), "sql")

def load_sql(filename: str) -> str:
    filepath = os.path.join(SQL_DIR, filename)
    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()

def run_sql_file(session: Session, filename: str):
    sql = load_sql(filename)
    return session.execute(text(sql)).all()

def get_client_totals_raw(session):
    return run_sql_file(session, "client_totals_2_1.sql")

def get_category_children_raw(session):
    return run_sql_file(session, "category_children_count_2_2.sql")

def get_top5_products_raw(session):
    return run_sql_file(session, "top5_products_last_month.sql")


