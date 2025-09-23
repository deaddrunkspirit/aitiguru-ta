import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timedelta
from random import randint

from app.db import crud
from app.db.models import Base, Client, Category, Product, Order, OrderItem

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+psycopg2://testuser:someeasypassword@localhost:5432/aitiguru_ta")

engine = create_engine(DATABASE_URL, echo=False, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


def create_mock_data():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    with SessionLocal() as session:
        clients = [
            Client(name="Alice", address="123 Main St"),
            Client(name="Bob", address="456 Oak Ave"),
            Client(name="Charlie", address="789 Pine Rd"),
        ]
        session.add_all(clients)
        session.flush()

        cat_electronics = Category(name="Electronics")
        cat_computers = Category(name="Computers", parent=cat_electronics)
        cat_phones = Category(name="Phones", parent=cat_electronics)

        cat_home = Category(name="Home")
        cat_furniture = Category(name="Furniture", parent=cat_home)
        cat_kitchen = Category(name="Kitchen", parent=cat_home)

        categories = [cat_electronics, cat_computers, cat_phones, cat_home, cat_furniture, cat_kitchen]
        session.add_all(categories)
        session.flush()

        products = [
            Product(name="Laptop", price=1000.0, category=cat_computers),
            Product(name="Desktop PC", price=1500.0, category=cat_computers),
            Product(name="Smartphone", price=800.0, category=cat_phones),
            Product(name="Tablet", price=600.0, category=cat_phones),
            Product(name="Sofa", price=400.0, category=cat_furniture),
            Product(name="Dining Table", price=300.0, category=cat_furniture),
            Product(name="Blender", price=100.0, category=cat_kitchen),
            Product(name="Microwave", price=200.0, category=cat_kitchen),
        ]
        session.add_all(products)
        session.flush()

        orders = []
        for client in clients:
            for _ in range(randint(1, 3)):
                order = Order(
                    client=client,
                    created_at=datetime.utcnow() - timedelta(days=randint(0, 60))
                )
                session.add(order)
                session.flush()

                available_products = products.copy()
                num_items = min(randint(1, 5), len(available_products))
                chosen_products = [available_products.pop(randint(0, len(available_products)-1)) for _ in range(num_items)]

                for product in chosen_products:
                    order_item = OrderItem(
                        order=order,
                        product=product,
                        quantity=randint(1, 5),
                        price=product.price
                    )
                    session.add(order_item)
        session.commit()
        print("Mock data created successfully!")


def main():

    create_mock_data()

    with SessionLocal() as session:
        print("=== ORM: Client Totals ===")
        client_totals = crud.get_client_totals(session)
        for row in client_totals:
            print(row)

        print("\n=== RAW: Client Totals ===")
        client_totals_raw = crud.get_client_totals_raw(session)
        for row in client_totals_raw:
            print(row)

        print("\n=== ORM: Category Children ===")
        category_children = crud.get_category_children(session)
        for row in category_children:
            print(row)

        print("\n=== RAW: Category Children ===")
        category_children_raw = crud.get_category_children_raw(session)
        for row in category_children_raw:
            print(row)

        print("\n=== ORM: Top 5 Products Last Month ===")
        top5_products = crud.get_top5_products(session)
        for row in top5_products:
            print(row)

        print("\n=== RAW: Top 5 Products Last Month ===")
        top5_products_raw = crud.get_top5_products_raw(session)
        for row in top5_products_raw:
            print(row)

if __name__ == "__main__":
    main()

