from database import Base
from sqlalchemy import Column, Integer, Boolean , Text ,String , ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy_utils import ChoiceType


class User(Base):
    __tablename__ = "user"
    id = Column(Integer, primary_key=True)
    username = Column(String(25) , unique=True)
    email = Column(String(75) , unique=True)
    password = Column(Text , nullable=True)
    is_staff = Column(Boolean , default=False)
    is_active = Column(Boolean , default=True)
    orders = relationship("Order", back_populates="user")

    def __repr__(self):
        return f"User('{self.username}','{self.email}','{self.password}')"

class Order(Base):
    __tablename__ = "orders"
    ORDER_STATUSES = (
        ("PENDING", "pending"),
        ("IN_TRANSIT", "in_transit"),
        ("DELIVERED", "delivered"),
    )
    id = Column(Integer, primary_key=True)
    quantity = Column(Integer , nullable=False)
    order_status = Column(ChoiceType(choices=ORDER_STATUSES), default="PENDING")
    user_id = Column(Integer, ForeignKey('user.id'))
    user = relationship("User" , back_populates="orders")
    product_id = Column(Integer, ForeignKey('product.id'))
    product = relationship("Product" , back_populates="orders")

    def __repr__(self):
        return f"Order('{self.order_status}','{self.user_id}','{self.product_id}')"


class Product(Base):
    __tablename__ = "product"
    id = Column(Integer, primary_key=True)
    name = Column(String(125) )
    price = Column(Integer)
    orders = relationship("Order", back_populates="product")

    def __repr__(self):
        return f"Product('{self.name}','{self.price}')"