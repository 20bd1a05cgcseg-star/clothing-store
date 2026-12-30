import logging
import uuid
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.exc import DataError, OperationalError
from sqlalchemy.exc import TimeoutError as PoolTimeoutError
from sqlalchemy.orm import Session

from app import catalog
from app.config import settings
from app.database import get_session
from app.models import Audience
from app.schemas import FilterOptions, ProductDetail, ProductPage, SortOrder

logger = logging.getLogger(__name__)

app = FastAPI(title="Clothing Store API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_methods=["*"],
    allow_headers=["*"],
)

DatabaseSession = Annotated[Session, Depends(get_session)]
Text = Annotated[str | None, Query(max_length=100)]
Cents = Annotated[int | None, Query(ge=0, le=10_000_000)]


class Health(BaseModel):
    status: str
    environment: str
    database: str


@app.exception_handler(OperationalError)
@app.exception_handler(PoolTimeoutError)
def database_unavailable(request: Request, error: Exception) -> JSONResponse:
    """Tell the caller to try again, without showing them any database details."""
    logger.error("Database unavailable: %s", type(error).__name__)
    return JSONResponse(status_code=503, content={"detail": "The database is not available"})


@app.exception_handler(DataError)
def value_not_accepted(request: Request, error: Exception) -> JSONResponse:
    return JSONResponse(status_code=422, content={"detail": "A value could not be understood"})


@app.get("/health")
def health(session: DatabaseSession) -> Health:
    try:
        session.execute(text("SELECT 1"))
        database = "connected"
    except (OperationalError, PoolTimeoutError):
        database = "not connected"
    return Health(status="ok", environment=settings.environment, database=database)


@app.get("/products")
def list_products(
    session: DatabaseSession,
    q: Text = None,
    category: Text = None,
    audience: Audience | None = None,
    size: Text = None,
    color: Text = None,
    fabric: Text = None,
    min_price_cents: Cents = None,
    max_price_cents: Cents = None,
    in_stock: bool = False,
    sort: SortOrder = SortOrder.NAME,
    page: Annotated[int, Query(ge=1, le=1000)] = 1,
) -> ProductPage:
    filters = catalog.ProductFilters(
        q=q,
        category=category,
        audience=audience,
        size=size,
        color=color,
        fabric=fabric,
        min_price_cents=min_price_cents,
        max_price_cents=max_price_cents,
        in_stock=in_stock,
    )
    return catalog.search_products(session, filters, sort, page)


@app.get("/products/{product_id}")
def show_product(product_id: uuid.UUID, session: DatabaseSession) -> ProductDetail:
    product = catalog.get_product(session, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@app.get("/filters")
def show_filters(session: DatabaseSession) -> FilterOptions:
    return catalog.get_filter_options(session)
