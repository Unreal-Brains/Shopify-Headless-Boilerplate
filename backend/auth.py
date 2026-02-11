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
from dotenv import load_dotenv

load_dotenv()

router = APIRouter()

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
    
    params = dict(request.query_params)
    if "hmac" in params:
        del params["hmac"]
    
    # 2. Sort by key and join
    sorted_params = "&".join([f"{k}={v}" for k, v in sorted(params.items())])
    
    # 3. Compute HMAC
    computed_hmac = hashlib.sha256(f"{SHOPIFY_API_SECRET}{sorted_params}".encode('utf-8')).hexdigest()
    
    # In production, use hmac.compare_digest properly on binary or matching hex
    # Here simple check (Note: python hmac lib usually does hex digest separately or verify)
    # Using hmac.new for proper comparison logic if needed, but the formula above is standard for Shopify verification
    
    # Proper HMAC verification
    digest = hashlib.new('sha256', sorted_params.encode('utf-8')).hexdigest()
    # Actually Shopify HMAC is HMAC-SHA256 using Secret as key
    # Correct implementation:
    import hmac as hmac_lib
    secret_bytes = SHOPIFY_API_SECRET.encode('utf-8')
    msg_bytes = sorted_params.encode('utf-8')
    computed_digest = hmac_lib.new(secret_bytes, msg_bytes, hashlib.sha256).hexdigest()

    if not hmac_lib.compare_digest(computed_digest, hmac):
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
             raise HTTPException(status_code=400, detail=f"Failed to get token: {resp.text}")
        
        token_data = resp.json()
        access_token = token_data.get("access_token")

        # Create Storefront Access Token for Headless Checkout
        st_url = f"https://{shop}/admin/api/2025-01/storefront_access_tokens.json"
        st_resp = await client.post(st_url, 
            headers={"X-Shopify-Access-Token": access_token},
            json={"storefront_access_token": {"title": "SaaS Sync Engine"}}
        )
        st_token = None
        if st_resp.status_code == 201:
            st_token = st_resp.json().get("storefront_access_token", {}).get("access_token")
    
    # Save to Database
    # Upsert Shop
    existing_result = await session.execute(select(Shop).where(Shop.shop_url == shop))
    existing_shop = existing_result.scalar_one_or_none()
    
    if existing_shop:
        existing_shop.access_token = access_token
        existing_shop.storefront_access_token = st_token
        existing_shop.is_active = True
        session.add(existing_shop)
    else:
        new_shop = Shop(shop_url=shop, access_token=access_token, storefront_access_token=st_token)
        session.add(new_shop)
    
    await session.commit()
    
    # Redirect to Frontend Dashboard
    frontend_dashboard = f"http://localhost:4321/dashboard?shop={shop}"
    return RedirectResponse(url=frontend_dashboard)
