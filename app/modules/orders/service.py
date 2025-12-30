from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.exc import IntegrityError
from modules.orders.models import Order, OrderItem
from modules.products.models import Product
from fastapi import HTTPException
from typing import List

# --- Cart to Order Conversion (Checkout) ---
async def checkout(user_id: int, order_items: List[dict], db: AsyncSession) -> Order:
    if not order_items:
        raise HTTPException(status_code=400, detail="Cart is empty")
    total = 0
    order_item_data = []
    try:
        for item in order_items:
            result = await db.execute(select(Product).where(Product.id == item['product_id']))
            product = result.scalar_one_or_none()
            if not product:
                raise HTTPException(status_code=404, detail=f"Product {item['product_id']} not found")
            if item['quantity'] < 1 or product.stock < item['quantity']:
                raise HTTPException(status_code=400, detail=f"Insufficient stock for product {product.name}")
            total += product.price * item['quantity']
            order_item_data.append((product, item['quantity'], product.price))
        order = Order(user_id=user_id, total=total, status="pending")
        db.add(order)
        await db.commit()
        await db.refresh(order)
        for product, quantity, price in order_item_data:
            order_item = OrderItem(order_id=order.id, product_id=product.id, quantity=quantity, price=price)
            db.add(order_item)
            product.stock -= quantity
        await db.commit()
        await db.refresh(order)
        return order
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=500, detail="Order creation failed due to a database error")

# --- Order History ---
async def get_order_history(user_id: int, db: AsyncSession) -> List[Order]:
    result = await db.execute(select(Order).where(Order.user_id == user_id).order_by(Order.created_at.desc()))
    return result.scalars().all()

# --- Order Status Tracking ---
async def update_order_status(order_id: int, status_str: str, db: AsyncSession) -> Order:
    order = await db.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    order.status = status_str.lower()
    await db.commit()
    await db.refresh(order)
    return order

# --- Get Order by ID (with permission check) ---
async def get_order(order_id: int, user_id: int, db: AsyncSession) -> Order:
    order = await db.get(Order, order_id)
    if not order or order.user_id != user_id:
        raise HTTPException(status_code=404, detail="Order not found or not owned by user")
    return order

async def list_all_orders(db: AsyncSession) -> list[Order]:
    result = await db.execute(select(Order).order_by(Order.created_at.desc()))
    return result.scalars().all()


async def delete_order(order_id: int, db: AsyncSession) -> None:
    order = await db.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    await db.delete(order)
    await db.commit()