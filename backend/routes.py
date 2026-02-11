from fastapi import APIRouter
from fastapi.responses import RedirectResponse
import os

router = APIRouter()
frontend_url = "http://localhost:4321"

@router.get("/dashboard")
async def dashboard_redirect(shop: str):
    return RedirectResponse(f"{frontend_url}/dashboard?shop={shop}")
