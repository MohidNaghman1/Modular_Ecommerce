from sqlalchemy import Column, Integer, String,ForeignKey,Text,DateTime, CheckConstraint, UniqueConstraint
from datetime import datetime
from sqlalchemy.orm import relationship
from database import Base


class Product(Base):
    """Model for products in the e-commerce application."""
    __tablename__ = 'products'

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String, unique=True, index=True, nullable=False)
    price = Column(Integer, nullable=False)
    stock = Column(Integer, default=0, nullable=False)

    order_items = relationship("OrderItem", back_populates="product")
    reviews = relationship("Review", back_populates="product")
    categories = relationship("ProductCategoryAssociation", back_populates="product")

    @property
    def average_rating(self) -> float:
        if not self.reviews:
            return 0.0
        return round(sum(review.rating for review in self.reviews) / len(self.reviews), 2)
    
class Category(Base):
    """Model for product categories in the e-commerce application."""
    __tablename__ = 'categories'

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String, unique=True, index=True, nullable=False)
    description = Column(String, nullable=True)

    products = relationship("ProductCategoryAssociation", back_populates="category")
    
class ProductCategoryAssociation(Base):
    """Association table for many-to-many relationship between products and categories."""
    __tablename__ = 'category_product_association'

    category_id = Column(Integer, ForeignKey('categories.id'), primary_key=True)
    product_id = Column(Integer, ForeignKey('products.id'), primary_key=True)

    category = relationship("Category", back_populates="products")
    product = relationship("Product", back_populates="categories")

class Review(Base):
    """Model for product reviews in the e-commerce application."""
    __tablename__ = 'reviews'

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    rating = Column(Integer, nullable=False)
    comment = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.now, nullable=False)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)

    __table_args__ = (
        CheckConstraint('rating >= 1 AND rating <= 5', name='rating_range'),
        UniqueConstraint('user_id', 'product_id', name='unique_product_user_review'),
    )

    product = relationship("Product", back_populates="reviews")
    user = relationship("User", back_populates="reviews")