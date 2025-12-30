from sqlalchemy import Column, Integer, String,ForeignKey
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime

class Order(Base):
    """Model for orders in the e-commerce application."""
    __tablename__ = 'orders'

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    total = Column(Integer, nullable=False)
    status = Column(String, default="pending", nullable=False)  # Always lowercase
    created_at = Column(String, default=datetime.utcnow().isoformat(), nullable=False)

    user = relationship("User", back_populates="orders")
    order_items = relationship("OrderItem", back_populates="order")


    def __repr__(self):
        return f"Order(id={self.id}, user_id={self.user_id}, total={self.total}, status={self.status}, created_at={self.created_at})"
    

class OrderItem(Base):
    """Model for order items in the e-commerce application."""
    __tablename__ = 'order_items'

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    order_id = Column(Integer, ForeignKey('orders.id'), nullable=False)
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False)
    quantity = Column(Integer, nullable=False)
    price = Column(Integer, nullable=False)

    order = relationship("Order", back_populates="order_items")
    product = relationship("Product", back_populates="order_items")

    def __repr__(self):
        return f"OrderItem(id={self.id}, order_id={self.order_id}, product_id={self.product_id}, quantity={self.quantity}, price={self.price})"