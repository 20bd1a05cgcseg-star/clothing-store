import uuid
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select, update
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from app.database import get_session
from app.main import app
from app.models import Inventory, Product, Variant
from app.sizes import size_order


def search(client: TestClient, **filters: Any) -> dict[str, Any]:
    response = client.get("/products", params=filters)
    assert response.status_code == 200, response.text
    result: dict[str, Any] = response.json()
    return result


def names(result: dict[str, Any]) -> list[str]:
    return [item["name"] for item in result["items"]]


def find_product(session: Session, name: str) -> Product:
    return session.scalars(select(Product).where(Product.name == name)).one()


def set_reserved(session: Session, sku: str, reserved: int) -> None:
    variant_id = select(Variant.id).where(Variant.sku == sku).scalar_subquery()
    session.execute(
        update(Inventory).where(Inventory.variant_id == variant_id).values(reserved=reserved)
    )


def test_phase_1_goal_kids_blue_size_6_with_real_stock(client: TestClient) -> None:
    result = search(client, audience="kids", color="Blue", size="6")

    assert "Pullover Hoodie" in names(result)
    for item in result["items"]:
        detail = client.get(f"/products/{item['id']}").json()
        [variant] = [v for v in detail["variants"] if (v["color"], v["size"]) == ("Blue", "6")]
        assert item["audience"] == "kids"
        assert item["colors"] == ["Blue"]
        assert item["available"] == variant["available"]


def test_filters_must_match_the_same_item(client: TestClient, session: Session) -> None:
    hoodie = find_product(session, "Pullover Hoodie")
    session.execute(
        update(Variant)
        .where(Variant.product_id == hoodie.id, Variant.color == "Blue", Variant.size == "6")
        .values(is_active=False)
    )
    # It still comes in blue, and still comes in size 6, but not both together.
    result = search(client, audience="kids", color="Blue", size="6")
    assert "Pullover Hoodie" not in names(result)


@pytest.mark.parametrize(
    ("words", "expected"),
    [
        ("women's jeans", ["High Rise Jeans"]),
        ("flannel shirts", ["Brushed Flannel Shirt", "Snap Flannel Shirt"]),
        ("yellow dress", ["Summer Slip Dress", "Twirl Dress"]),
        ("OXFORD", ["Oxford Shirt"]),
        ("spaceship", []),
    ],
)
def test_search_words(client: TestClient, words: str, expected: list[str]) -> None:
    assert names(search(client, q=words)) == expected


@pytest.mark.parametrize("words", ["", "   ", "'; DROP TABLE products; --", '"', "a & | !"])
def test_odd_search_words_do_not_break_the_shop(client: TestClient, words: str) -> None:
    search(client, q=words)
    assert search(client)["total"] == 40


def test_text_the_database_cannot_store_is_refused(client: TestClient) -> None:
    assert client.get("/products", params={"q": "\x00"}).status_code == 422


def test_a_parent_category_includes_the_categories_under_it(client: TestClient) -> None:
    tops = search(client, category="tops")["total"]
    parts = ["t-shirts", "shirts", "sweaters", "hoodies"]

    assert tops == sum(search(client, category=part)["total"] for part in parts)


def test_price_filter_and_sort(client: TestClient) -> None:
    result = search(client, min_price_cents=2000, max_price_cents=3000, sort="price_low")
    prices = [item["lowest_price_cents"] for item in result["items"]]

    assert prices
    assert prices == sorted(prices)
    assert all(2000 <= price <= 3000 for price in prices)


def test_pages_cover_every_product_once(client: TestClient) -> None:
    first = search(client)
    ids = [
        item["id"]
        for page in range(1, first["page_count"] + 1)
        for item in search(client, page=page)["items"]
    ]
    assert len(ids) == len(set(ids)) == first["total"] == 40


def test_br_inv_3_available_is_on_hand_minus_reserved(client: TestClient, session: Session) -> None:
    hoodie = find_product(session, "Pullover Hoodie")
    [variant] = [v for v in hoodie.variants if v.sku == "K05-BLUE-6"]
    set_reserved(session, "K05-BLUE-6", 2)

    detail = client.get(f"/products/{hoodie.id}").json()
    [shown] = [v for v in detail["variants"] if v["sku"] == "K05-BLUE-6"]
    [card] = search(client, q="pullover hoodie", color="Blue", size="6")["items"]

    assert shown["available"] == card["available"] == variant.inventory.on_hand - 2
    assert "on_hand" not in shown
    assert "reserved" not in shown


def test_br_inv_4_fully_reserved_shows_out_of_stock(client: TestClient, session: Session) -> None:
    hoodie = find_product(session, "Pullover Hoodie")
    [variant] = [v for v in hoodie.variants if v.sku == "K05-BLUE-6"]
    set_reserved(session, "K05-BLUE-6", variant.inventory.on_hand)
    filters = {"q": "pullover hoodie", "color": "Blue", "size": "6"}

    [card] = search(client, **filters)["items"]
    assert card["stock_label"] == "Out of stock"
    assert search(client, **filters, in_stock=True)["items"] == []


def test_br_inv_6_retired_products_are_hidden(client: TestClient, session: Session) -> None:
    dino = find_product(session, "Dino Tee")
    dino.is_active = False
    session.flush()

    assert names(search(client, q="dino")) == []
    assert client.get(f"/products/{dino.id}").status_code == 404


def test_unknown_product_is_not_found(client: TestClient) -> None:
    assert client.get(f"/products/{uuid.uuid4()}").status_code == 404
    assert client.get("/products/not-an-id").status_code == 422


def test_sizes_are_in_shopper_order(client: TestClient) -> None:
    sizes = client.get("/filters").json()["sizes"]

    assert sizes[:6] == ["XS", "S", "M", "L", "XL", "XXL"]
    assert sizes[-8:] == ["2T", "3T", "4T", "6", "8", "10", "12", "14"]
    assert sizes == sorted(sizes, key=size_order)


def test_a_database_problem_gives_a_polite_answer(client: TestClient) -> None:
    def broken_session() -> None:
        raise OperationalError("SELECT 1", {}, Exception("secret-host refused"))

    app.dependency_overrides[get_session] = broken_session
    response = client.get("/products")

    assert response.status_code == 503
    assert "secret-host" not in response.text
