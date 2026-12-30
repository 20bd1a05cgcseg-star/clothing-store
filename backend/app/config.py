from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Settings read from environment variables, or from backend/.env on a laptop."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    environment: str = "local"
    cors_origins: str = "http://localhost:3000"
    # The local database from docker-compose.yml. Render replaces this with Supabase's address.
    database_url: str = "postgresql://postgres:postgres@localhost:5433/clothing_store"

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def sqlalchemy_url(self) -> str:
        """The same address, naming the driver we installed (psycopg)."""
        return self.database_url.strip().replace("postgresql://", "postgresql+psycopg://", 1)


settings = Settings()
