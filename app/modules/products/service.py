from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from modules.products.models import Product, Category, ProductCategoryAssociation, Review
from fastapi import HTTPException
from typing import List, Optional

# --- Product CRUD ---
async def create_product(name: str, price: int, stock: int, category_ids: List[int], db: AsyncSession) -> Product:
    result = await db.execute(select(Product).where(Product.name == name))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Product with this name already exists")
    product = Product(name=name, price=price, stock=stock)
    db.add(product)
    await db.commit()
    await db.refresh(product)
    for cat_id in category_ids:
        assoc = ProductCategoryAssociation(product_id=product.id, category_id=cat_id)
        db.add(assoc)
    await db.commit()
    await db.refresh(product)
    return product

async def get_product(product_id: int, db: AsyncSession) -> Product:
    product = await db.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

async def update_product(product_id: int, db: AsyncSession, **kwargs) -> Product:
    product = await get_product(product_id, db)
    for key, value in kwargs.items():
        if hasattr(product, key) and value is not None:
            setattr(product, key, value)
    await db.commit()
    await db.refresh(product)
    return product

async def delete_product(product_id: int, db: AsyncSession) -> None:
    product = await get_product(product_id, db)
    await db.delete(product)
    await db.commit()

# --- Category CRUD ---
async def create_category(name: str, description: Optional[str], db: AsyncSession) -> Category:
    result = await db.execute(select(Category).where(Category.name == name))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Category with this name already exists")
    category = Category(name=name, description=description)
    db.add(category)
    await db.commit()
    await db.refresh(category)
    return category

async def get_category(category_id: int, db: AsyncSession) -> Category:
    category = await db.get(Category, category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return category

async def update_category(category_id: int, db: AsyncSession, **kwargs) -> Category:
    category = await get_category(category_id, db)
    for key, value in kwargs.items():
        if hasattr(category, key) and value is not None:
            setattr(category, key, value)
    await db.commit()
    await db.refresh(category)
    return category

async def delete_category(category_id: int, db: AsyncSession) -> None:
    category = await get_category(category_id, db)
    await db.delete(category)
    await db.commit()

# --- Product Search & Filtering ---
async def search_products(q: Optional[str], category_id: Optional[int], min_price: Optional[int], max_price: Optional[int], db: AsyncSession) -> List[Product]:
    stmt = select(Product)
    if q:
        like = f"%{q}%"
        stmt = stmt.where(Product.name.ilike(like))
    if category_id:
        stmt = stmt.join(ProductCategoryAssociation).where(ProductCategoryAssociation.category_id == category_id)
    if min_price is not None:
        stmt = stmt.where(Product.price >= min_price)
    if max_price is not None:
        stmt = stmt.where(Product.price <= max_price)
    result = await db.execute(stmt)
    return result.scalars().all()

# --- Review System ---
async def add_review(product_id: int, user_id: int, rating: int, comment: Optional[str], db: AsyncSession) -> Review:
    result = await db.execute(select(Review).where(Review.product_id == product_id, Review.user_id == user_id))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="User has already reviewed this product")
    review = Review(product_id=product_id, user_id=user_id, rating=rating, comment=comment)
    db.add(review)
    await db.commit()
    await db.refresh(review)
    return review

async def update_review(review_id: int, user_id: int, db: AsyncSession, rating: Optional[int] = None, comment: Optional[str] = None) -> Review:
    review = await db.get(Review, review_id)
    if not review or review.user_id != user_id:
        raise HTTPException(status_code=404, detail="Review not found or not owned by user")
    if rating is not None:
        review.rating = rating
    if comment is not None:
        review.comment = comment
    await db.commit()
    await db.refresh(review)
    return review

async def delete_review(review_id: int, user_id: int, db: AsyncSession) -> None:
    review = await db.get(Review, review_id)
    if not review or review.user_id != user_id:
        raise HTTPException(status_code=404, detail="Review not found or not owned by user")
    await db.delete(review)
    await db.commit()

# --- Stock Tracking ---
async def adjust_stock(product_id: int, amount: int, db: AsyncSession) -> Product:
    product = await get_product(product_id, db)
    product.stock += amount
    if product.stock < 0:
        raise HTTPException(status_code=400, detail="Insufficient stock")
    await db.commit()
    await db.refresh(product)
    return product
