"""Add stock from the terminal, until the staff dashboard arrives in Phase 3.

Example: uv run python -m app.receive_stock K05-BLUE-6 10
"""

import argparse

from sqlalchemy import select

from app.database import SessionLocal
from app.inventory import record_movement
from app.models import MovementType, Variant


def main() -> None:
    parser = argparse.ArgumentParser(description="Record new stock arriving at the warehouse")
    parser.add_argument("sku", help="the item, such as K05-BLUE-6")
    parser.add_argument("quantity", type=int, help="how many arrived")
    parser.add_argument("--reason", default="Delivery received")
    options = parser.parse_args()
    if options.quantity <= 0:
        parser.error("quantity must be more than zero")

    with SessionLocal() as session:
        variant = session.scalar(select(Variant).where(Variant.sku == options.sku.upper()))
        if variant is None:
            parser.error(f"no item has the SKU {options.sku}")
        record_movement(session, variant.id, MovementType.RECEIVE, options.quantity, options.reason)
        session.commit()
        session.refresh(variant.inventory)
        print(f"{variant.sku} now has {variant.inventory.on_hand} on hand.")


if __name__ == "__main__":
    main()
