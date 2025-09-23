from fastapi import HTTPException
from app.db.models import Order, OrderItem, Product
from sqlalchemy.orm import Session


class OrdersService:
    def add_product_to_order(self, session: Session, order_id: int, product_id: int, quantity: int):
        order = session.get(Order, order_id)
        if not order:
            raise HTTPException(status_code=404, detail=f"Order {order_id} not found")

        product = session.get(Product, product_id)
        if not product:
            raise HTTPException(status_code=404, detail=f"Product {product_id} not found")

        order_item = next((item for item in order.items if item.product_id == product_id), None)
        if order_item:
            order_item.quantity += quantity
        else:
            new_item = OrderItem(
                order=order,
                product=product,
                quantity=quantity,
                price=product.price
            )
            session.add(new_item)

        session.commit()
        session.refresh(order)
        return {"order_id": order_id, "product_id": product_id, "quantity": quantity}

