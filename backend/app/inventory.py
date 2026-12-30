"""Stock rules. Every change to stock goes through this file."""

import uuid

from sqlalchemy import update
from sqlalchemy.orm import Session

from app.models import Inventory, InventoryMovement, MovementType

# BR-INV-4: from 1 to this many left, the shop shows "Only N left".
LOW_STOCK_LIMIT = 5


def stock_label(available: int) -> str:
    """BR-INV-4: the words a customer sees for the number available."""
    if available <= 0:
        return "Out of stock"
    if available <= LOW_STOCK_LIMIT:
        return f"Only {available} left"
    return f"{available} in stock"


def record_movement(
    session: Session,
    variant_id: uuid.UUID,
    movement_type: MovementType,
    quantity: int,
    reason: str,
) -> None:
    """BR-INV-2: change the stock on hand and write down why, together.

    The caller commits. Both changes are saved, or neither is.
    A change that would take stock below zero is refused by the database (BR-INV-5).
    """
    if movement_type not in (MovementType.RECEIVE, MovementType.ADJUST):
        raise NotImplementedError(f"'{movement_type}' movements arrive in a later phase")
    if movement_type == MovementType.RECEIVE and quantity <= 0:
        raise ValueError("Received stock must be more than zero")

    # The database does the adding, so two changes at the same moment both count.
    # scalar_one() raises an error if this variant has no stock row to change.
    session.execute(
        update(Inventory)
        .where(Inventory.variant_id == variant_id)
        .values(on_hand=Inventory.on_hand + quantity)
        .returning(Inventory.variant_id)
    ).scalar_one()
    session.add(
        InventoryMovement(
            variant_id=variant_id, type=movement_type, quantity=quantity, reason=reason
        )
    )
