from typing import List, Any, Optional
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

class PageMeta(BaseModel):
    page: int
    size: int
    total: int
    pages: int

class PaginatedResponse(BaseModel):
    data: List[Any]
    meta: PageMeta



async def paginate(query, page: int = 1, size: int = 10, db: Optional[AsyncSession] = None):
    # query: SQLAlchemy select() or ORM query
    if db is not None:
        # Async usage
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await db.execute(count_query)
        total = total_result.scalar_one()
        pages = (total + size - 1) // size
        stmt = query.offset((page - 1) * size).limit(size)
        result = await db.execute(stmt)
        items = result.scalars().all()
    else:
        # Sync fallback (should not be used in your async app)
        total = query.count()
        pages = (total + size - 1) // size
        items = query.offset((page - 1) * size).limit(size).all()
    return {
        "data": items,
        "meta": {
            "page": page,
            "size": size,
            "total": total,
            "pages": pages
        }
    }

# Usage in routers:
# @router.get("/", response_model=PaginatedResponse)
# def list_items(page: int = Query(1, ge=1), size: int = Query(10, ge=1, le=100), db: Session = Depends(session)):
#     query = db.query(Model)
#     return paginate(query, page, size)
