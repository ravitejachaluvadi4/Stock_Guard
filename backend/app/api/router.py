from fastapi import APIRouter

from app.api.health import router as health_router
from app.modules.auth.router import router as auth_router
from app.modules.analytics.router import router as analytics_router
from app.modules.products.router import router as products_router
from app.modules.warehouses.router import router as warehouses_router
from app.modules.inventory.router import router as inventory_router
from app.modules.suppliers.router import router as suppliers_router
from app.modules.purchase_orders.router import router as purchase_orders_router
from app.modules.transfers.router import router as transfers_router
from app.modules.users.router import router as users_router

api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(auth_router, prefix="/api/v1")
api_router.include_router(analytics_router, prefix="/api/v1")
api_router.include_router(users_router, prefix="/api/v1")
api_router.include_router(products_router, prefix="/api/v1")
api_router.include_router(warehouses_router, prefix="/api/v1")
api_router.include_router(inventory_router, prefix="/api/v1")
api_router.include_router(suppliers_router, prefix="/api/v1")
api_router.include_router(purchase_orders_router, prefix="/api/v1")
api_router.include_router(transfers_router, prefix="/api/v1")
