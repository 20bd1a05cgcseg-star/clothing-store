from fastapi.testclient import TestClient

from app.config import Settings


def test_health_reports_ok(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["database"] == "connected"


def test_only_listed_websites_may_call_the_api_from_a_browser(client: TestClient) -> None:
    allowed = client.get("/health", headers={"Origin": "http://localhost:3000"})
    blocked = client.get("/health", headers={"Origin": "https://evil.example"})

    assert allowed.headers["access-control-allow-origin"] == "http://localhost:3000"
    assert "access-control-allow-origin" not in blocked.headers


def test_cors_origins_are_split_on_commas() -> None:
    settings = Settings(cors_origins="https://a.example, https://b.example")

    assert settings.cors_origin_list == ["https://a.example", "https://b.example"]


def test_a_supabase_address_works_as_it_is_copied() -> None:
    settings = Settings(database_url="postgresql://user:pw@db.example:5432/postgres")

    assert settings.sqlalchemy_url == "postgresql+psycopg://user:pw@db.example:5432/postgres"
