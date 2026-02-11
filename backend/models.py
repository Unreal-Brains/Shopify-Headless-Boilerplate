from datetime import datetime
from typing import Optional
from sqlmodel import Field, SQLModel

class Shop(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    shop_url: str = Field(index=True, unique=True)
    access_token: str
    storefront_access_token: Optional[str] = Field(default=None)
    offline_token: Optional[str] = Field(default=None)
    installed_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = Field(default=True)

class Product(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    shopify_id: str = Field(index=True) # Not strictly unique anymore across shops
    shopify_variant_id: str = Field(default="")
    title: str
    handle: str = Field(index=True)
    status: str = Field(default="ACTIVE")
    description: Optional[str] = None
    price: str
    currency: str = Field(default="INR")
    image_url: Optional[str] = None
    shop_url: str = Field(index=True) # Link to Shop
    updated_at: datetime = Field(default_factory=datetime.utcnow)

# Note: In a real app, combine shopify_id + shop_url for a Unique Constraint.
