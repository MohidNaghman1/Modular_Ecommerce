from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from modules.orders.service import checkout, get_order_history, update_order_status, get_order, list_all_orders,delete_order
from shared.response import success_response, error_response
from shared.exceptions import AppException
from modules.auth.dependencies import get_current_user, require_permission
from database import session
from modules.orders.schema import OrderOut, OrderItemIn, OrderStatusUpdate

order_router = APIRouter(prefix="/orders", tags=["orders"])


@order_router.get("/", response_model=List[OrderOut], dependencies=[Depends(require_permission("view_orders"))])
async def list_all_orders_endpoint(db: AsyncSession = Depends(session)):
    try:
        orders = await list_all_orders(db)
        return success_response(orders)
    except (HTTPException, AppException) as e:
        return error_response(str(e.detail), status_code=getattr(e, 'status_code', 400))

@order_router.post("/checkout", response_model=OrderOut, dependencies=[Depends(require_permission("create_order"))])
async def checkout_endpoint(
    items: List[OrderItemIn],
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(session)
):
    try:
        order = await checkout(current_user.id, [item.dict() for item in items], db)
        return success_response(order)
    except (HTTPException, AppException) as e:
        return error_response(str(e.detail), status_code=getattr(e, 'status_code', 400))

@order_router.get("/history", response_model=List[OrderOut], dependencies=[Depends(require_permission("view_orders"))])
async def order_history_endpoint(current_user=Depends(get_current_user), db: AsyncSession = Depends(session)):
    try:
        orders = await get_order_history(current_user.id, db)
        return success_response(orders)
    except (HTTPException, AppException) as e:
        return error_response(str(e.detail), status_code=getattr(e, 'status_code', 400))

@order_router.get("/{order_id}", response_model=OrderOut, dependencies=[Depends(require_permission("view_orders"))])
async def get_order_endpoint(order_id: int, current_user=Depends(get_current_user), db: AsyncSession = Depends(session)):
    try:
        order = await get_order(order_id, current_user.id, db)
        return success_response(order)
    except (HTTPException, AppException) as e:
        return error_response(str(e.detail), status_code=getattr(e, 'status_code', 404))

@order_router.put("/{order_id}/status", response_model=OrderOut, dependencies=[Depends(require_permission("update_order"))])
async def update_order_status_endpoint(order_id: int, data: OrderStatusUpdate, db: AsyncSession = Depends(session)):
    try:
        order = await update_order_status(order_id, data.status, db)
        return success_response(order)
    except (HTTPException, AppException) as e:
        return error_response(str(e.detail), status_code=getattr(e, 'status_code', 400))

@order_router.delete("/{order_id}", status_code=204, dependencies=[Depends(require_permission("delete_order"))])
async def delete_order_endpoint(order_id: int, db: AsyncSession = Depends(session)):
    try:
        await delete_order(order_id, db)
        return success_response(message="Order deleted successfully")
    except (HTTPException, AppException) as e:
        return error_response(str(e.detail), status_code=getattr(e, 'status_code', 400))