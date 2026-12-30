"""The shapes of the answers the API sends. Stock appears only as "available" (BR-INV-3)."""

import enum
import uuid

from pydantic import BaseModel

from app.models import Audience


class SortOrder(enum.StrEnum):
    NAME = "name"
    PRICE_LOW = "price_low"
    PRICE_HIGH = "price_high"


class CategoryOut(BaseModel):
    name: str
    slug: str
    parent_slug: str | None


class ProductCard(BaseModel):
    """One product in the search results. Price and stock cover only the variants that matched."""

    id: uuid.UUID
    name: str
    brand: str
    audience: Audience
    colors: list[str]
    image_url: str | None
    lowest_price_cents: int
    highest_price_cents: int
    available: int
    stock_label: str


class ProductPage(BaseModel):
    items: list[ProductCard]
    total: int
    page: int
    page_count: int


class VariantOut(BaseModel):
    sku: str
    size: str
    color: str
    price_cents: int
    available: int
    stock_label: str


class ImageOut(BaseModel):
    color: str
    url: str


class ProductDetail(BaseModel):
    id: uuid.UUID
    name: str
    description: str
    brand: str
    fabric: str
    audience: Audience
    category: CategoryOut
    lowest_price_cents: int
    images: list[ImageOut]
    variants: list[VariantOut]


class FilterOptions(BaseModel):
    """Everything a shopper can choose from in the filter panel."""

    audiences: list[Audience]
    categories: list[CategoryOut]
    sizes: list[str]
    colors: list[str]
    fabrics: list[str]
