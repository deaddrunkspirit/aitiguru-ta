import os
from decimal import Decimal
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from app.db.models import Base, Client, Category, Product, Order, OrderItem
from app.db.crud import (
    get_client_totals_raw,
    get_top5_products_raw,
    get_category_children_raw
)

TEST_DATABASE_URL = os.environ.get("TEST_DATABASE_URL")
TEST_DATABASE_URL = TEST_DATABASE_URL if TEST_DATABASE_URL is not None else "postgresql+psycopg2://testuser:someeasypassword@localhost:5432/aitiguru_ta"

pytestmark = pytest.mark.skipif(not TEST_DATABASE_URL, reason="Set TEST_DATABASE_URL to run DB tests")

@pytest.fixture(scope="module")
def engine():
    engine = create_engine(TEST_DATABASE_URL, future=True)
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def session(engine):
    with Session(engine) as session:
        yield session
        session.rollback()


def seed_data(session: Session):
    c1 = Client(name="Alice", address="Somewhere 1")
    c2 = Client(name="Bob", address="Somewhere 2")
    session.add_all([c1, c2])
    session.flush()

    root = Category(name="Root", parent_id=None)
    child_a = Category(name="A", parent=root)
    child_b = Category(name="B", parent=root)
    sub_b1 = Category(name="B1", parent=child_b)
    session.add_all([root, child_a, child_b, sub_b1])
    session.flush()

    p1 = Product(name="Apple", quantity=100, price=Decimal("1.00"), category=child_a)
    p2 = Product(name="Banana", quantity=50, price=Decimal("0.50"), category=child_b)
    p3 = Product(name="Carrot", quantity=200, price=Decimal("0.20"), category=sub_b1)
    session.add_all([p1, p2, p3])
    session.flush()

    o1 = Order(client_id=c1.id)
    o2 = Order(client_id=c2.id)
    session.add_all([o1, o2])
    session.flush()

    oi1 = OrderItem(order_id=o1.id, product_id=p1.id, quantity=10, price=p1.price)
    oi2 = OrderItem(order_id=o1.id, product_id=p2.id, quantity=5, price=p2.price)
    oi3 = OrderItem(order_id=o2.id, product_id=p1.id, quantity=2, price=p1.price)
    oi4 = OrderItem(order_id=o2.id, product_id=p3.id, quantity=20, price=p3.price)
    session.add_all([oi1, oi2, oi3, oi4])
    session.commit()

    return {
        "clients": (c1, c2),
        "products": (p1, p2, p3),
        "orders": (o1, o2),
        "categories": (root, child_a, child_b, sub_b1),
    }


def test_get_client_totals(session):
    data = seed_data(session)
    rows = get_client_totals_raw(session)
    by_name = {r[1]: r[2] for r in rows}
    assert by_name["Alice"] == Decimal("12.50")
    assert by_name["Bob"] == Decimal("6.00")


def test_children_count(session):
    seed_data(session)
    rows = get_category_children_raw(session)
    root_row = next((r for r in rows if r[1] == "Root"), None)
    assert root_row is not None
    assert root_row[2] == 2


def test_top5_products_last_month(session):
    seed_data(session)
    rows = get_top5_products_raw(session)
    names = [r[0] for r in rows]
    assert "Carrot" in names
    assert "Apple" in names
    assert "Banana" in names

