import hmac
import hashlib
import base64
import os
import httpx
from fastapi import Request, HTTPException
from dotenv import load_dotenv

load_dotenv()

SHOPIFY_API_SECRET = os.getenv("SHOPIFY_API_SECRET")

# Multi-tenant Webhook Verification
async def verify_shopify_webhook(request: Request):
    """
    Middleware/Dependency to verify Shopify HMAC header using APP SECRET.
    """
    if not SHOPIFY_API_SECRET:
         raise HTTPException(status_code=500, detail="Server config error: Missing SHOPIFY_API_SECRET")

    hmac_header = request.headers.get("X-Shopify-Hmac-Sha256")
    if not hmac_header:
        # Some webhooks (like GDPR) might differ, but product updates usually have it.
        raise HTTPException(status_code=401, detail="Missing Shopify HMAC header")

    body = await request.body()
    digest = hmac.new(
        SHOPIFY_API_SECRET.encode("utf-8"),
        body,
        hashlib.sha256
    ).digest()
    
    computed_hmac = base64.b64encode(digest).decode("utf-8")

    if not hmac.compare_digest(computed_hmac, hmac_header):
        raise HTTPException(status_code=401, detail="Invalid Shopify HMAC signature")
    
    return True

# Multi-tenant Fetch Logic
async def fetch_shopify_products(shop_url: str, access_token: str):
    """
    Fetch all products from Shopify Admin API for a specific shop.
    """
    if not shop_url or not access_token:
        raise ValueError("Missing shop_url or access_token")

    # Ensure no protocol in shop_url for the API call if standard myshopify domain
    # Usually: https://{shop}.myshopify.com/admin/api/...
    # API URL Construction
    if not shop_url.startswith("http"):
        api_url = f"https://{shop_url}/admin/api/2025-01/graphql.json"
    else:
        # If full URL provided, ensure correct path
        api_url = f"{shop_url.rstrip('/')}/admin/api/2025-01/graphql.json"

    query = """
    {
      shop {
        currencyCode
      }
      products(first: 10) {
        edges {
          node {
            id
            title
            handle
            status
            description
            variants(first: 1) {
              edges {
                node {
                  id
                  price
                }
              }
            }
            images(first: 1) {
              edges {
                node {
                  url
                }
              }
            }
            updatedAt
          }
        }
      }
    }
    """
    
    async with httpx.AsyncClient() as client:
        for attempt in range(3):
            try:
                response = await client.post(
                    api_url,
                    headers={
                        "X-Shopify-Access-Token": access_token,
                        "Content-Type": "application/json"
                    },
                    json={"query": query}
                )
                if response.status_code == 429:
                    import asyncio
                    wait = int(response.headers.get("Retry-After", 2))
                    print(f"Rate limited. Waiting {wait}s...")
                    await asyncio.sleep(wait)
                    continue

                response.raise_for_status()
                result = response.json()
                if "errors" in result:
                    raise Exception(f"Shopify Admin API Errors: {result['errors']}")
                return result
            except httpx.HTTPStatusError as e:
                if e.response.status_code != 429 or attempt == 2:
                    print(f"HTTP Error fetching from {shop_url}: {e.response.text}")
                    raise e
            except Exception as e:
                print(f"Error fetching products from {shop_url}: {attempt} {e}")
                if attempt == 2: raise e
        raise Exception("Max retries exceeded")
