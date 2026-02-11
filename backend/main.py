from datetime import datetime
import uuid
from typing import List

from fastapi import FastAPI, Depends, WebSocket, BackgroundTasks, WebSocketDisconnect, Request, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session, select
from sqlalchemy.ext.asyncio import AsyncSession
from dotenv import load_dotenv

from database import engine, init_db, get_session
from models import Product, Shop
from shopify_service import verify_shopify_webhook, fetch_shopify_products

load_dotenv()

# --- Logging ---
import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --- App Lifecycle ---
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield

app = FastAPI(lifespan=lifespan)

# --- CORS ---
origins = [
    "http://localhost:3000",
    "http://localhost:4321",
    "*",
    "https://admin.shopify.com"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- WebSocket Manager ---
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)

manager = ConnectionManager()

# --- Auth Router ---
# Usually in separate file, but simplified here or imported
from auth import router as auth_router
app.include_router(auth_router)

# --- Multi-tenant Endpoints ---

@app.get("/")
async def root():
    return {"message": "Multi-tenant Shopify Sync Engine Live"}

@app.get("/api/shops/{shop_url}")
async def get_shop_status(shop_url: str, session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(Shop).where(Shop.shop_url == shop_url))
    shop = result.scalar_one_or_none()
    if not shop:
        return {"connected": False}
    return {
        "connected": True, 
        "installed_at": shop.installed_at,
        "storefront_access_token": shop.storefront_access_token
    }

@app.post("/sync/{shop_url}")
async def sync_shop(
    shop_url: str,
    background_tasks: BackgroundTasks,
    session: AsyncSession = Depends(get_session)
):
    """
    Sync logic for a specific shop.
    """
    # 1. Fetch Token
    result = await session.execute(select(Shop).where(Shop.shop_url == shop_url))
    shop = result.scalar_one_or_none()
    
    if not shop or not shop.access_token:
        raise HTTPException(status_code=404, detail="Shop not installed or active")
        
    # Kick off background sync
    background_tasks.add_task(perform_sync, shop_url, shop.access_token)
    return {"status": "success", "message": "Sync started in background"}

async def perform_sync(shop_url: str, access_token: str):
    from database import engine
    from sqlalchemy.orm import sessionmaker
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        try:
            # 2. Fetch from Shopify
            logger.info(f"Syncing products for {shop_url}...")
            await manager.broadcast(f"Syncing starts for {shop_url}...")
            data = await fetch_shopify_products(shop_url, access_token)
            
            if not data or "data" not in data or "products" not in data["data"]:
                logger.error(f"Malformed response from Shopify: {data}")
                await manager.broadcast(f"Sync failed for {shop_url}: Invalid API response")
                return

            currency = data["data"].get("shop", {}).get("currencyCode", "INR")
            products_raw = data["data"]["products"]["edges"]
            logger.info(f"Fetched {len(products_raw)} products from Shopify with currency {currency}.")
            synced_count = 0
            
            for edge in products_raw:
                node = edge["node"]
                s_id = node["id"]
                title = node["title"]
                handle = node["handle"]
                status = node.get("status", "ACTIVE")
                desc = node["description"]
                
                if status != "ACTIVE":
                    logger.warning(f"Product {title} ({handle}) is {status}. Permalinks may fail.")
                
                price = "0.00"
                s_variant_id = ""
                variants = node.get("variants", {}).get("edges", [])
                if variants:
                    price = variants[0]["node"]["price"]
                    s_variant_id = variants[0]["node"]["id"]
                    
                image_url = None
                if node.get("images", {}).get("edges"):
                    image_url = node["images"]["edges"][0]["node"]["url"]
                
                # Upsert
                existing_result = await session.execute(
                    select(Product).where(Product.shopify_id == s_id).where(Product.shop_url == shop_url)
                )
                existing = existing_result.scalar_one_or_none()
                
                if existing:
                    existing.title = title
                    existing.handle = handle
                    existing.status = status
                    existing.description = desc
                    existing.price = price
                    existing.currency = currency
                    existing.image_url = image_url
                    existing.shopify_variant_id = s_variant_id
                    existing.updated_at = datetime.utcnow()
                    session.add(existing)
                else:
                    new_p = Product(
                        shopify_id=s_id,
                        shopify_variant_id=s_variant_id,
                        title=title,
                        handle=handle,
                        status=status,
                        description=desc,
                        price=price,
                        currency=currency,
                        image_url=image_url,
                        shop_url=shop_url
                    )
                    session.add(new_p)
                synced_count += 1
                
            await session.commit()
            await manager.broadcast(f"Synced {synced_count} products for {shop_url}")
            
        except Exception as e:
            logger.error(f"Sync failed for {shop_url}: {e}")
            await manager.broadcast(f"Sync error for {shop_url}: {str(e)}")

@app.get("/api/products")
async def get_products(shop_url: str = None, session: AsyncSession = Depends(get_session)):
    """
    Fetch synced products from DB. Optional shop_url filter.
    """
    query = select(Product)
    if shop_url:
        query = query.where(Product.shop_url == shop_url)
    
    result = await session.execute(query)
    return result.scalars().all()


@app.get("/api/products/{handle}")
async def get_product_by_handle(handle: str, session: AsyncSession = Depends(get_session)):
    """
    Fetch a single product by its handle.
    """
    result = await session.execute(select(Product).where(Product.handle == handle))
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@app.post("/webhook/shopify")
async def shopify_webhook(
    request: Request,
    verified: bool = Depends(verify_shopify_webhook),
    session: AsyncSession = Depends(get_session)
):
    """
    Multi-tenant webhook handler. 
    Ideally, inspect 'X-Shopify-Shop-Domain' header to identify shop.
    """
    shop_domain = request.headers.get("X-Shopify-Shop-Domain")
    if not shop_domain:
        # Fallback or error
        logger.warning("Webhook received without Shop Domain header")
        return {"status": "ignored"}
        
    payload = await request.json()
    logger.info(f"Webhook for {shop_domain}: {payload.get('id')}")
    
    # Logic similar to sync updates, but using shop_domain for `shop_url`
    # ... (simplified for brevity, main logic is in manual sync above)
    
    return {"status": "processed"}

@app.websocket("/ws/sync-status")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
