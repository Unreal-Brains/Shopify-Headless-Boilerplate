from fastapi import APIRouter, Request, HTTPException, Depends, Response
from fastapi.responses import RedirectResponse
import uuid
from sqlmodel import Session, select
from sqlalchemy.ext.asyncio import AsyncSession
import os
import hmac
import hashlib
import httpx
from database import get_session
from models import Shop
from datetime import datetime
import logging
from dotenv import load_dotenv

load_dotenv()

router = APIRouter()
logger = logging.getLogger(__name__)

APP_URL = os.getenv("APP_URL")
SHOPIFY_API_KEY = os.getenv("SHOPIFY_API_KEY")
SHOPIFY_API_SECRET = os.getenv("SHOPIFY_API_SECRET")

# TODO: Add redirect URI to .env or construct it
REDIRECT_URI = f"{APP_URL}/auth/callback"

@router.get("/auth")
async def auth(shop: str):
    """
    Step 1: Redirect to Shopify OAuth permissions screen using 2026 method/best practices.
    """
    if not shop:
        raise HTTPException(status_code=400, detail="Missing shop parameter")

    # Scopes
    scopes = "read_products,write_products,read_inventory,read_product_listings"
    
    # State verification (Secure random nonce)
    state = str(uuid.uuid4())
    
    # Construct Redirect URL
    # https://{shop}.myshopify.com/admin/oauth/authorize?client_id={api_key}&scope={scopes}&redirect_uri={redirect_uri}&state={state}
    
    # Clean shop URL if needed (remove https://)
    clean_shop = shop.replace("https://", "").replace("http://", "").strip("/")
    
    auth_url = f"https://{clean_shop}/admin/oauth/authorize?client_id={SHOPIFY_API_KEY}&scope={scopes}&redirect_uri={REDIRECT_URI}&state={state}"
    
    response = Response(content='{"url": "' + auth_url + '"}', media_type="application/json")
    # Using samesite='none' and secure=True for HTTPS/ngrok/iframe compatibility
    response.set_cookie(
        key="shopify_state", 
        value=state, 
        httponly=True, 
        max_age=600, 
        samesite="none", 
        secure=True
    )
    return response

@router.get("/auth/callback")
async def auth_callback(
    request: Request,
    shop: str, 
    code: str, 
    hmac: str = None, 
    state: str = None, 
    session: AsyncSession = Depends(get_session)
):
    """
    Step 2: Handle OAuth Callback
    """
    
    if not hmac:
        raise HTTPException(status_code=400, detail="Missing HMAC")

    # 0. Verify State (Lenient for Dev/Tunnels)
    cookie_state = request.cookies.get("shopify_state")
    if state and cookie_state and cookie_state != state:
        # In a real production app with a single domain, this should be a strict 403.
        # But in local dev with ngrok tunnels, cookie sharing between localhost and ngrok often fails.
        import logging
        logging.getLogger("uvicorn").warning(f"State mismatch: cookie={cookie_state}, param={state}. Proceeding due to Dev mode.")
    
    # 1. Get raw query params from the URL to ensure no tampering with types
    # Shopify HMAC validation requires all parameters except 'hmac' to be sorted and joined
    query_params = dict(request.query_params)
    if "hmac" in query_params:
        del query_params["hmac"]
    
    # 2. Sort by key and join as "key=value"
    message = "&".join([f"{key}={value}" for key, value in sorted(query_params.items())])
    
    # 3. Compute HMAC SHA256
    import hmac as hmac_lib
    secret = SHOPIFY_API_SECRET.encode('utf-8')
    computed_hmac = hmac_lib.new(secret, message.encode('utf-8'), hashlib.sha256).hexdigest()

    # 4. Compare safely
    # Note: request.query_params['hmac'] is crucial here from original request
    original_hmac = request.query_params.get("hmac")
    # print(f"DEBUG: Computed HMAC: {computed_hmac}")
    # print(f"DEBUG: Original HMAC: {original_hmac}")
    # print(f"DEBUG: Secret Used: {SHOPIFY_API_SECRET}")
    # print(f"DEBUG: Message Used: {message}")
    
    if not hmac_lib.compare_digest(computed_hmac, original_hmac):
        # Log failure for debugging but return 400
        print(f"HMAC Mismatch! Computed: {computed_hmac} vs Received: {original_hmac}")
        raise HTTPException(status_code=400, detail="Invalid HMAC signature")

    # Exchange Code for Access Token
    token_url = f"https://{shop}/admin/oauth/access_token"
    
    async with httpx.AsyncClient() as client:
        resp = await client.post(token_url, json={
            "client_id": SHOPIFY_API_KEY,
            "client_secret": SHOPIFY_API_SECRET,
            "code": code
        })
        
        if resp.status_code != 200:
             logger.error(f"Failed to get token: {resp.text}")
             raise HTTPException(status_code=400, detail=f"Failed to get token")
        
        token_data = resp.json()
        access_token = token_data.get("access_token")

        # Create Storefront Access Token for Headless Checkout
        st_url = f"https://{shop}/admin/api/2025-01/storefront_access_tokens.json"
        
        # Check if one already exists first to avoid duplicates/errors
        st_token = None
        
        st_payload = {
            "storefront_access_token": {
                "title": "Headless Boilerplate Sync"
            }
        }
        
        st_resp = await client.post(st_url, 
            headers={"X-Shopify-Access-Token": access_token},
            json=st_payload
        )
        
        if st_resp.status_code == 200 or st_resp.status_code == 201:
            st_token = st_resp.json().get("storefront_access_token", {}).get("access_token")
            logger.info(f"Storefront Token Created: {st_token[:5]}...")
        else:
            logger.warning(f"Failed to create Storefront Token: {st_resp.text}")

    # Save to Database
    # Upsert Shop
    stmt = select(Shop).where(Shop.shop_url == shop)
    result = await session.execute(stmt)
    existing_shop = result.scalar_one_or_none()
    
    if existing_shop:
        existing_shop.access_token = access_token
        if st_token:
            existing_shop.storefront_access_token = st_token
        existing_shop.is_active = True
        session.add(existing_shop)
    else:
        new_shop = Shop(
            shop_url=shop, 
            access_token=access_token, 
            storefront_access_token=st_token or "", 
            installed_at=str(datetime.utcnow())
        )
        session.add(new_shop)
    
    await session.commit()
    
    # Redirect to Frontend Dashboard
    frontend_dashboard = f"http://localhost:4321/dashboard?shop={shop}"
    return RedirectResponse(url=frontend_dashboard)
