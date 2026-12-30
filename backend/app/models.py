"""The database tables, as Python classes. Rules named BR-... are in the business rules doc."""

import enum
import uuid
from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, MetaData, UniqueConstraint, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    # Fixed names for constraints, so a later migration can refer to them.
    metadata = MetaData(
        naming_convention={
            "ix": "ix_%(table_name)s_%(column_0_name)s",
            "uq": "uq_%(table_name)s_%(column_0_name)s",
            "ck": "ck_%(table_name)s_%(constraint_name)s",
            "fk": "fk_%(table_name)s_%(column_0_name)s",
            "pk": "pk_%(table_name)s",
        }
    )
    type_annotation_map = {datetime: DateTime(timezone=True)}


class Audience(enum.StrEnum):
    MEN = "men"
    WOMEN = "women"
    YOUNG_ADULTS = "young_adults"
    KIDS = "kids"


class MovementType(enum.StrEnum):
    RECEIVE = "receive"
    ADJUST = "adjust"
    RESERVE = "reserve"
    RELEASE = "release"
    SHIP = "ship"
    RETURN = "return"
    WRITE_OFF = "write_off"


def one_of(column: str, choices: type[enum.StrEnum]) -> str:
    """SQL for a check that a column holds one of the listed values."""
    values = ", ".join(f"'{choice.value}'" for choice in choices)
    return f"{column} IN ({values})"


class IdAndTimes:
    """Columns that almost every table has."""

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True, server_default=func.gen_random_uuid(), sort_order=-1
    )
    created_at: Mapped[datetime] = mapped_column(server_default=func.now(), sort_order=98)
    updated_at: Mapped[datetime] = mapped_column(
        server_default=func.now(), onupdate=func.now(), sort_order=99
    )


class Category(IdAndTimes, Base):
    __tablename__ = "categories"

    name: Mapped[str]
    slug: Mapped[str] = mapped_column(unique=True)
    parent_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("categories.id"))

    parent: Mapped["Category | None"] = relationship(remote_side="Category.id")


class Product(IdAndTimes, Base):
    """One style, such as "Oxford Shirt". What a customer buys is one of its variants."""

    __tablename__ = "products"
    __table_args__ = (CheckConstraint(one_of("audience", Audience), name="audience"),)

    category_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("categories.id"), index=True)
    name: Mapped[str]
    description: Mapped[str]
    audience: Mapped[str]
    fabric: Mapped[str]
    brand: Mapped[str]
    # BR-INV-6: a product is retired with False, never deleted.
    is_active: Mapped[bool] = mapped_column(server_default="true")

    category: Mapped[Category] = relationship()
    images: Mapped[list["ProductImage"]] = relationship(order_by="ProductImage.sort_order")
    variants: Mapped[list["Variant"]] = relationship(back_populates="product")


class ProductImage(IdAndTimes, Base):
    __tablename__ = "product_images"

    product_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("products.id"), index=True)
    color: Mapped[str]
    url: Mapped[str]
    sort_order: Mapped[int] = mapped_column(server_default="0")


class Variant(IdAndTimes, Base):
    """BR-INV-1: one product in one size and one color, with its own SKU and price."""

    __tablename__ = "variants"
    __table_args__ = (
        UniqueConstraint("product_id", "size", "color"),
        CheckConstraint("price_cents > 0", name="price_above_zero"),
        CheckConstraint("weight_grams > 0", name="weight_above_zero"),
    )

    product_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("products.id"))
    sku: Mapped[str] = mapped_column(unique=True)
    size: Mapped[str]
    color: Mapped[str]
    price_cents: Mapped[int]
    weight_grams: Mapped[int]
    is_active: Mapped[bool] = mapped_column(server_default="true")

    product: Mapped[Product] = relationship(back_populates="variants")
    inventory: Mapped["Inventory"] = relationship(back_populates="variant")


class Inventory(Base):
    """The stock of one variant. Change it only with record_movement in inventory.py (BR-INV-2)."""

    __tablename__ = "inventory"
    __table_args__ = (
        # BR-INV-5: the database itself refuses stock below zero.
        CheckConstraint("on_hand >= 0", name="on_hand_not_negative"),
        CheckConstraint("reserved >= 0", name="reserved_not_negative"),
        CheckConstraint("reserved <= on_hand", name="reserved_within_on_hand"),
        CheckConstraint("reorder_level >= 0", name="reorder_level_not_negative"),
    )

    variant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("variants.id"), primary_key=True)
    on_hand: Mapped[int] = mapped_column(server_default="0")
    reserved: Mapped[int] = mapped_column(server_default="0")
    reorder_level: Mapped[int] = mapped_column(server_default="5")
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now(), onupdate=func.now())

    variant: Mapped[Variant] = relationship(back_populates="inventory")


class InventoryMovement(Base):
    """One line in the stock history. The database refuses to edit or delete these rows."""

    __tablename__ = "inventory_movements"
    __table_args__ = (
        CheckConstraint(one_of("type", MovementType), name="type"),
        CheckConstraint("quantity <> 0", name="quantity_not_zero"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True, server_default=func.gen_random_uuid(), sort_order=-1
    )
    variant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("variants.id"), index=True)
    type: Mapped[str]
    quantity: Mapped[int]
    reason: Mapped[str]
    # order_id and employee_id join this table in the phases that create those tables.
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
