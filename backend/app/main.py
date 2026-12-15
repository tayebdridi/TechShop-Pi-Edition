
import asyncio
from contextlib import asynccontextmanager
from backend.app.core.scheduler import expiration_loop
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI
from backend.app.database import Base, engine

# Importing models to ensure they are registered with SQLAlchemy
from backend.app.models.product_model import Product
from backend.app.models.order_model import Order, OrderItem
from backend.app.models.seller_earning_model import SellerEarning
from backend.app.models.order_dispute_model import OrderDispute

# Importing routers for different API endpoints
from backend.app.api.routes.country_config_routes import router as country_config_router
from backend.app.api.routes.seller_shipping_routes import router as seller_shipping_router
from backend.app.api.routes.user_routes import router as user_router
from backend.app.api.routes.seller_routes import router as seller_router
from backend.app.api.routes.store_routes import router as store_router
from backend.app.api.routes.product_routes import router as products_router
from backend.app.api.routes.cart_routes import router as cart_router
from backend.app.api.routes.auth_routes import router as auth_router
from backend.app.api.routes.orders_routes import router as orders_router
from backend.app.api.routes.country_routes import router as country_router
from backend.app.api.routes.admin_routes import router as admin_router
from backend.app.api.routes.notification_routes import router as notification_router

# FastAPI application instance
@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler_task = asyncio.create_task(expiration_loop())

    yield

    scheduler_task.cancel()

    try:
        await scheduler_task
    except asyncio.CancelledError:
        pass

# FastAPI application instance
app = FastAPI(
    lifespan=lifespan,
    title="TechShop Pi Edition",
    description="E-commerce platform powered by Pi Network",
    version="0.1.0"
)

app.include_router(country_config_router, prefix="/api")
app.include_router(seller_shipping_router, prefix="/api")
app.include_router(user_router, prefix="/api")
app.include_router(auth_router, prefix="/api")
app.include_router(seller_router, prefix="/api")
app.include_router(store_router, prefix="/api")
app.include_router(products_router, prefix="/api")
app.include_router(cart_router, prefix="/api")
app.include_router(admin_router, prefix="/api")
app.include_router(notification_router, prefix="/api")


# CORS middleware configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://192.168.100.13:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

app.include_router(orders_router, prefix="/api")

@app.get("/")
async def root():
    return {
        "application": "TechShop Pi Edition",
        "status": "running",
        "version": "0.1.0"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}

app.include_router(country_router, prefix="/api")
