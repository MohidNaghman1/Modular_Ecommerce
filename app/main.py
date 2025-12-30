from fastapi import FastAPI

from modules.auth.router import auth_router
from modules.users.router import user_router
from modules.products.router import product_router
from modules.orders.router import order_router
from modules.admin.router import router as admin_router

app = FastAPI()


# Register routers
app.include_router(auth_router)
app.include_router(user_router)
app.include_router(product_router)
app.include_router(order_router)
app.include_router(admin_router)