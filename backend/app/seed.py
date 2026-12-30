"""Fill an empty database with the demo catalog. Run it with: uv run python -m app.seed"""

from itertools import cycle

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.inventory import record_movement
from app.models import Category, Inventory, MovementType, Product, ProductImage, Variant
from app.seed_data import BRANDS, CATEGORIES, STARTING_STOCK, STYLES, Style

XXL_EXTRA_CENTS = 200


def seed(session: Session) -> int:
    """Add the catalog and return how many variants were added. Does nothing the second time."""
    if session.scalar(select(func.count()).select_from(Product)):
        return 0

    categories: dict[str, Category] = {}
    for name, slug, parent_slug in CATEGORIES:
        parent = categories[parent_slug] if parent_slug else None
        categories[slug] = Category(name=name, slug=slug, parent=parent)
    session.add_all(categories.values())

    variants: list[Variant] = []
    for style in STYLES:
        product = make_product(style, categories[style.category])
        session.add(product)
        variants.extend(product.variants)
    session.flush()  # sends the rows, so each variant now has its id

    # BR-INV-2: even the first stock arrives as a movement. Sold-out items received nothing.
    for variant, quantity in zip(variants, cycle(STARTING_STOCK), strict=False):
        if quantity > 0:
            record_movement(
                session, variant.id, MovementType.RECEIVE, quantity, "Opening stock (demo data)"
            )
    session.commit()
    return len(variants)


def make_product(style: Style, category: Category) -> Product:
    return Product(
        category=category,
        name=style.name,
        description=style.description,
        audience=style.audience,
        fabric=style.fabric,
        brand=BRANDS[style.audience],
        images=[
            # Drawings made by the website. Real photos would have their own addresses here.
            ProductImage(
                color=color, url=f"/garments/{style.category}/{color.lower()}", sort_order=order
            )
            for order, color in enumerate(style.colors)
        ],
        variants=[
            Variant(
                sku=f"{style.code}-{color}-{size}".upper(),
                size=size,
                color=color,
                # BR-INV-1: the price is on the variant, so a bigger size can cost more.
                price_cents=style.price_cents + (XXL_EXTRA_CENTS if size == "XXL" else 0),
                weight_grams=style.weight_grams,
                inventory=Inventory(),
            )
            for color in style.colors
            for size in style.sizes
        ],
    )


if __name__ == "__main__":
    with SessionLocal() as session:
        added = seed(session)
    print(f"Added {added} items." if added else "The catalog is already there. Nothing changed.")
