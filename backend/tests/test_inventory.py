import uuid

import pytest
from sqlalchemy import delete, func, select, text, update
from sqlalchemy.exc import DBAPIError, IntegrityError, NoResultFound
from sqlalchemy.orm import Session

from app.inventory import record_movement, stock_label
from app.models import Inventory, InventoryMovement, MovementType, Variant
from app.seed import seed


def get_variant(session: Session, sku: str) -> Variant:
    return session.scalars(select(Variant).where(Variant.sku == sku)).one()


def test_br_inv_1_sku_is_unique(session: Session) -> None:
    variant = get_variant(session, "K05-BLUE-6")
    session.add(
        Variant(
            product_id=variant.product_id,
            sku=variant.sku,
            size="99",
            color="Blue",
            price_cents=100,
            weight_grams=100,
        )
    )
    with pytest.raises(IntegrityError, match="uq_variants_sku"):
        session.flush()


def test_br_inv_2_stock_changes_together_with_its_history(session: Session) -> None:
    variant = get_variant(session, "K05-BLUE-6")
    before = variant.inventory.on_hand

    record_movement(session, variant.id, MovementType.RECEIVE, 7, "Delivery")
    session.flush()
    session.refresh(variant.inventory)

    movement = session.scalars(
        select(InventoryMovement).where(
            InventoryMovement.variant_id == variant.id, InventoryMovement.reason == "Delivery"
        )
    ).one()
    assert variant.inventory.on_hand == before + 7
    assert (movement.type, movement.quantity) == ("receive", 7)


def test_br_inv_2_history_adds_up_to_the_stock_on_hand(session: Session) -> None:
    moved = (
        select(InventoryMovement.variant_id, func.sum(InventoryMovement.quantity).label("total"))
        .group_by(InventoryMovement.variant_id)
        .subquery()
    )
    differences = session.scalar(
        select(func.count())
        .select_from(Inventory)
        .outerjoin(moved, moved.c.variant_id == Inventory.variant_id)
        .where(Inventory.on_hand != func.coalesce(moved.c.total, 0))
    )
    assert differences == 0


def test_br_inv_2_history_cannot_be_edited_or_deleted(session: Session) -> None:
    for change in (update(InventoryMovement).values(quantity=1), delete(InventoryMovement)):
        with pytest.raises(DBAPIError, match="append-only"), session.begin_nested():
            session.execute(change)


def test_br_inv_2_a_movement_needs_a_real_item(session: Session) -> None:
    with pytest.raises(NoResultFound):
        record_movement(session, uuid.uuid4(), MovementType.RECEIVE, 1, "Delivery")


def test_received_stock_must_be_more_than_zero(session: Session) -> None:
    variant = get_variant(session, "K05-BLUE-6")
    with pytest.raises(ValueError, match="more than zero"):
        record_movement(session, variant.id, MovementType.RECEIVE, -1, "Delivery")


def test_br_inv_5_stock_cannot_go_below_zero(session: Session) -> None:
    variant = get_variant(session, "K05-BLUE-6")
    too_many = -(variant.inventory.on_hand + 1)

    with pytest.raises(IntegrityError, match="on_hand_not_negative"):
        record_movement(session, variant.id, MovementType.ADJUST, too_many, "Count was wrong")


@pytest.mark.parametrize(
    ("available", "label"),
    [
        (0, "Out of stock"),
        (1, "Only 1 left"),
        (5, "Only 5 left"),
        (6, "6 in stock"),
    ],
)
def test_br_inv_4_stock_labels(available: int, label: str) -> None:
    assert stock_label(available) == label


def test_seeding_twice_changes_nothing(session: Session) -> None:
    count = select(func.count()).select_from(Variant)
    before = session.scalar(count)

    assert seed(session) == 0
    assert session.scalar(count) == before


def test_every_table_is_closed_to_browsers(session: Session) -> None:
    """Supabase can offer tables to browsers. Row-level security must be on for all of them."""
    open_tables = session.scalars(
        text(
            "SELECT relname FROM pg_class "
            "WHERE relnamespace = 'public'::regnamespace AND relkind = 'r' AND NOT relrowsecurity"
        )
    ).all()
    assert open_tables == []
