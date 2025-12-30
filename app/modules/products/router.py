from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from modules.products.schema import (
    ProductOut, ProductCreate, ProductUpdate,
    CategoryOut, CategoryCreate, CategoryUpdate,
    ReviewOut, ReviewCreate, ReviewUpdate
)
from modules.products.service import (
    create_product, get_product, update_product, delete_product,
    create_category, get_category, update_category, delete_category,
    search_products, add_review, update_review, delete_review, adjust_stock
)
from shared.response import success_response, error_response
from shared.pagination import paginate, PaginatedResponse
from shared.exceptions import AppException
from modules.auth.dependencies import get_current_user, require_permission
from database import session

product_router = APIRouter(prefix="/products", tags=["products"])


@product_router.post("/", response_model=ProductOut, dependencies=[Depends(require_permission("create_product"))])
async def create_product_endpoint(data: ProductCreate, db: AsyncSession = Depends(session)):
    try:
        product = await create_product(data.name, data.price, data.stock, data.category_ids, db)
        return success_response(product)
    except (HTTPException, AppException) as e:
        return error_response(str(e.detail), status_code=getattr(e, 'status_code', 400))

@product_router.get("/{product_id}", response_model=ProductOut)
async def get_product_endpoint(product_id: int, db: AsyncSession = Depends(session)):
    try:
        product = await get_product(product_id, db)
        return success_response(product)
    except (HTTPException, AppException) as e:
        return error_response(str(e.detail), status_code=getattr(e, 'status_code', 404))

@product_router.put("/{product_id}", response_model=ProductOut, dependencies=[Depends(require_permission("update_product"))])
async def update_product_endpoint(product_id: int, data: ProductUpdate, db: AsyncSession = Depends(session)):
    try:
        product = await update_product(product_id, db, **data.dict(exclude_unset=True))
        return success_response(product)
    except (HTTPException, AppException) as e:
        return error_response(str(e.detail), status_code=getattr(e, 'status_code', 400))

@product_router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_permission("delete_product"))])
async def delete_product_endpoint(product_id: int, db: AsyncSession = Depends(session)):
    try:
        await delete_product(product_id, db)
        return success_response(message="Product deleted successfully")
    except (HTTPException, AppException) as e:
        return error_response(str(e.detail), status_code=getattr(e, 'status_code', 400))

@product_router.post("/categories/", response_model=CategoryOut, dependencies=[Depends(require_permission("create_category"))])
async def create_category_endpoint(data: CategoryCreate, db: AsyncSession = Depends(session)):
    try:
        category = await create_category(data.name, data.description, db)
        return success_response(category)
    except (HTTPException, AppException) as e:
        return error_response(str(e.detail), status_code=getattr(e, 'status_code', 400))

@product_router.get("/categories/{category_id}", response_model=CategoryOut)
async def get_category_endpoint(category_id: int, db: AsyncSession = Depends(session)):
    try:
        category = await get_category(category_id, db)
        return success_response(category)
    except (HTTPException, AppException) as e:
        return error_response(str(e.detail), status_code=getattr(e, 'status_code', 404))

@product_router.put("/categories/{category_id}", response_model=CategoryOut, dependencies=[Depends(require_permission("update_category"))])
async def update_category_endpoint(category_id: int, data: CategoryUpdate, db: AsyncSession = Depends(session)):
    try:
        category = await update_category(category_id, db, **data.dict(exclude_unset=True))
        return success_response(category)
    except (HTTPException, AppException) as e:
        return error_response(str(e.detail), status_code=getattr(e, 'status_code', 400))

@product_router.delete("/categories/{category_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_permission("delete_category"))])
async def delete_category_endpoint(category_id: int, db: AsyncSession = Depends(session)):
    try:
        await delete_category(category_id, db)
        return success_response(message="Category deleted successfully")
    except (HTTPException, AppException) as e:
        return error_response(str(e.detail), status_code=getattr(e, 'status_code', 400))

# --- Product Search & Filtering ---
@product_router.get("/", response_model=PaginatedResponse)
async def search_products_endpoint(
    q: Optional[str] = None,
    category_id: Optional[int] = None,
    min_price: Optional[int] = None,
    max_price: Optional[int] = None,
    page: int = 1,
    size: int = 10,
    db: AsyncSession = Depends(session)
):
    try:
        products = await search_products(q, category_id, min_price, max_price, db)
        # You may want to paginate the list here if needed
        return success_response(products)
    except (HTTPException, AppException) as e:
        return error_response(str(e.detail), status_code=getattr(e, 'status_code', 400))

# --- Review System ---
@product_router.post("/{product_id}/reviews", response_model=ReviewOut, dependencies=[Depends(require_permission("review_product"))])
async def add_review_endpoint(product_id: int, data: ReviewCreate, current_user=Depends(get_current_user), db: AsyncSession = Depends(session)):
    try:
        review = await add_review(product_id, current_user.id, data.rating, data.comment, db)
        return success_response(review)
    except (HTTPException, AppException) as e:
        return error_response(str(e.detail), status_code=getattr(e, 'status_code', 400))

@product_router.put("/reviews/{review_id}", response_model=ReviewOut, dependencies=[Depends(require_permission("update_review"))])
async def update_review_endpoint(review_id: int, data: ReviewUpdate, current_user=Depends(get_current_user), db: AsyncSession = Depends(session)):
    try:
        review = await update_review(review_id, current_user.id, db, **data.dict(exclude_unset=True))
        return success_response(review)
    except (HTTPException, AppException) as e:
        return error_response(str(e.detail), status_code=getattr(e, 'status_code', 400))

@product_router.delete("/reviews/{review_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_permission("delete_review"))])
async def delete_review_endpoint(review_id: int, current_user=Depends(get_current_user), db: AsyncSession = Depends(session)):
    try:
        await delete_review(review_id, current_user.id, db)
        return success_response(message="Review deleted successfully")
    except (HTTPException, AppException) as e:
        return error_response(str(e.detail), status_code=getattr(e, 'status_code', 400))

@product_router.post("/{product_id}/adjust_stock", response_model=ProductOut, dependencies=[Depends(require_permission("update_product"))])
async def adjust_stock_endpoint(product_id: int, amount: int, db: AsyncSession = Depends(session)):
    try:
        product = await adjust_stock(product_id, amount, db)
        return success_response(product)
    except (HTTPException, AppException) as e:
        return error_response(str(e.detail), status_code=getattr(e, 'status_code', 400))
