"""Finding products. These functions only read from the database."""

import uuid
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from sqlalchemy import ColumnElement, func, literal_column, or_, select
from sqlalchemy.orm import Session, aliased, joinedload, selectinload

from app.inventory import stock_label
from app.models import Audience, Category, Inventory, Product, ProductImage, Variant
from app.schemas import (
    CategoryOut,
    FilterOptions,
    ImageOut,
    ProductCard,
    ProductDetail,
    ProductPage,
    SortOrder,
    VariantOut,
)
from app.sizes import size_order

PAGE_SIZE = 12

# BR-INV-3: what we can sell is what is on the shelf minus what is held for other customers.
AVAILABLE = Inventory.on_hand - Inventory.reserved

ParentCategory = aliased(Category)

# The word rules Postgres uses in searches, such as shirts = shirt.
ENGLISH: ColumnElement[Any] = literal_column("'english'::regconfig")


@dataclass
class ProductFilters:
    q: str | None = None
    category: str | None = None
    audience: Audience | None = None
    size: str | None = None
    color: str | None = None
    fabric: str | None = None
    min_price_cents: int | None = None
    max_price_cents: int | None = None
    in_stock: bool = False


def product_conditions(filters: ProductFilters) -> list[ColumnElement[bool]]:
    """Conditions on the product itself."""
    conditions: list[ColumnElement[bool]] = [Product.is_active.is_(True)]
    if filters.audience:
        conditions.append(Product.audience == filters.audience)
    if filters.fabric:
        conditions.append(Product.fabric == filters.fabric)
    if filters.category:
        # "tops" also finds products in the categories under it, such as "shirts".
        conditions.append(
            or_(Category.slug == filters.category, ParentCategory.slug == filters.category)
        )
    if filters.q and filters.q.strip():
        conditions.append(matches_words(filters.q))
    return conditions


def matches_words(words: str) -> ColumnElement[bool]:
    """Postgres full-text search. It ignores word endings, so "shirts" finds "shirt"."""
    colors = (
        select(func.string_agg(Variant.color, " "))
        .where(Variant.product_id == Product.id, Variant.is_active)
        .correlate(Product)  # look at this product only
        .scalar_subquery()
    )
    searchable_text = func.concat_ws(
        " ",
        Product.name,
        Product.brand,
        Product.fabric,
        func.replace(Product.audience, "_", " "),
        Category.name,
        colors,
    )
    return func.to_tsvector(ENGLISH, searchable_text).bool_op("@@")(
        func.websearch_to_tsquery(ENGLISH, words)
    )


def variant_conditions(filters: ProductFilters) -> list[ColumnElement[bool]]:
    """Conditions on the variant. One single variant must meet all of them.

    Otherwise "blue, size 6" could find a product that has blue only in size 8.
    """
    conditions: list[ColumnElement[bool]] = [Variant.is_active.is_(True)]
    if filters.size:
        conditions.append(Variant.size == filters.size)
    if filters.color:
        conditions.append(Variant.color == filters.color)
    if filters.min_price_cents is not None:
        conditions.append(Variant.price_cents >= filters.min_price_cents)
    if filters.max_price_cents is not None:
        conditions.append(Variant.price_cents <= filters.max_price_cents)
    if filters.in_stock:
        conditions.append(AVAILABLE > 0)
    return conditions


def search_products(
    session: Session, filters: ProductFilters, sort: SortOrder, page: int
) -> ProductPage:
    lowest_price = func.min(Variant.price_cents)
    colors = func.array_agg(Variant.color.distinct())

    # One row per product, with totals over the variants that matched.
    matches = (
        select(Product.id, colors, lowest_price, func.max(Variant.price_cents), func.sum(AVAILABLE))
        .join(Product.category)
        .outerjoin(ParentCategory, Category.parent_id == ParentCategory.id)
        .join(Product.variants)
        .join(Variant.inventory)
        .where(*product_conditions(filters), *variant_conditions(filters))
        .group_by(Product.id)
    )

    total = session.scalar(select(func.count()).select_from(matches.subquery())) or 0

    order_by: dict[SortOrder, ColumnElement[Any]] = {
        SortOrder.NAME: Product.name.asc(),
        SortOrder.PRICE_LOW: lowest_price.asc(),
        SortOrder.PRICE_HIGH: lowest_price.desc(),
    }
    # Product.id breaks ties, so a product never appears on two pages.
    rows = session.execute(
        matches.order_by(order_by[sort], Product.name, Product.id)
        .limit(PAGE_SIZE)
        .offset((page - 1) * PAGE_SIZE)
    ).all()

    products = {
        product.id: product
        for product in session.scalars(
            select(Product)
            .where(Product.id.in_([row[0] for row in rows]))
            .options(selectinload(Product.images))
        )
    }

    items = []
    for product_id, matched_colors, lowest, highest, available in rows:
        product = products[product_id]
        items.append(
            ProductCard(
                id=product.id,
                name=product.name,
                brand=product.brand,
                audience=Audience(product.audience),
                colors=list(matched_colors),
                image_url=image_for(product.images, matched_colors),
                lowest_price_cents=lowest,
                highest_price_cents=highest,
                available=available,
                stock_label=stock_label(available),
            )
        )

    page_count = (total + PAGE_SIZE - 1) // PAGE_SIZE
    return ProductPage(items=items, total=total, page=page, page_count=page_count)


def image_for(images: Sequence[ProductImage], colors: Sequence[str]) -> str | None:
    """The first picture in one of the colors, so a search for blue shows blue clothes."""
    for image in images:
        if image.color in colors:
            return image.url
    return None


def get_product(session: Session, product_id: uuid.UUID) -> ProductDetail | None:
    """One product with the live stock of every size and color. Retired products are hidden."""
    product = session.scalar(
        select(Product)
        .where(Product.id == product_id, Product.is_active)
        .options(
            joinedload(Product.category).joinedload(Category.parent),
            selectinload(Product.images),
            selectinload(Product.variants).joinedload(Variant.inventory),
        )
    )
    if product is None:
        return None

    variants = [variant for variant in product.variants if variant.is_active]
    if not variants:
        return None
    variants.sort(key=lambda variant: (variant.color, size_order(variant.size)))

    return ProductDetail(
        id=product.id,
        name=product.name,
        description=product.description,
        brand=product.brand,
        fabric=product.fabric,
        audience=Audience(product.audience),
        category=category_out(product.category),
        lowest_price_cents=min(variant.price_cents for variant in variants),
        images=[ImageOut(color=image.color, url=image.url) for image in product.images],
        variants=[variant_out(variant) for variant in variants],
    )


def variant_out(variant: Variant) -> VariantOut:
    available = variant.inventory.on_hand - variant.inventory.reserved
    return VariantOut(
        sku=variant.sku,
        size=variant.size,
        color=variant.color,
        price_cents=variant.price_cents,
        available=available,
        stock_label=stock_label(available),
    )


def category_out(category: Category) -> CategoryOut:
    return CategoryOut(
        name=category.name,
        slug=category.slug,
        parent_slug=category.parent.slug if category.parent else None,
    )


def get_filter_options(session: Session) -> FilterOptions:
    on_sale = (Product.is_active, Variant.is_active)
    sizes = session.scalars(select(Variant.size).join(Variant.product).where(*on_sale).distinct())
    colors = session.scalars(
        select(Variant.color).join(Variant.product).where(*on_sale).distinct().order_by("color")
    )
    fabrics = session.scalars(
        select(Product.fabric).join(Product.variants).where(*on_sale).distinct().order_by("fabric")
    )
    categories = session.scalars(
        select(Category).options(joinedload(Category.parent)).order_by(Category.name)
    )
    return FilterOptions(
        audiences=list(Audience),
        categories=[category_out(category) for category in categories],
        sizes=sorted(sizes, key=size_order),
        colors=list(colors),
        fabrics=list(fabrics),
    )
