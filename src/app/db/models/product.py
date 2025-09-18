from .base import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey
from typing import List


class Product(Base):
    __tablename__ = "products"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str]
    quantity: Mapped[int]
    price: Mapped[float]

    category_id: Mapped[int] = mapped_column(
        ForeignKey("categories.id"), nullable=False
    )
    
    category: Mapped["Category"] = relationship(
        "Category", back_populates="products"
    )

    order_items: Mapped[List["OrderItem"]] = relationship(
        "OrderItem", back_populates="product"
    )


