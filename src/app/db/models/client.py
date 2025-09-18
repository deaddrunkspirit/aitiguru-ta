from .base import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List


class Client(Base):
    __tablename__ = "clients"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str]
    address: Mapped[str]

    orders: Mapped[List["Order"]] = relationship(
        "Order", back_populates="client"
    )


