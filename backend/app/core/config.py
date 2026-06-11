from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    database_url: str = "sqlite:///./apollo_searcher.db"
    redis_url: str | None = None
    openai_api_key: str | None = None
    openai_query_model: str = "gpt-5.5"
    anthropic_api_key: str | None = None
    apollo_api_key: str | None = None
    email_verifier_api_key: str | None = None
    max_titles_per_job: int = 10
    max_keywords_per_job: int = 20
    max_candidates_per_job: int = 25
    max_enrichments_per_job: int = 10

    model_config = SettingsConfigDict(env_file=(".env", "../.env"), extra="ignore")

    @property
    def sqlalchemy_database_url(self) -> str:
        if self.database_url.startswith("postgresql://"):
            return self.database_url.replace("postgresql://", "postgresql+psycopg://", 1)
        if self.database_url.startswith("postgres://"):
            return self.database_url.replace("postgres://", "postgresql+psycopg://", 1)
        return self.database_url

    @property
    def is_sqlite(self) -> bool:
        return self.sqlalchemy_database_url.startswith("sqlite")

    @property
    def has_redis(self) -> bool:
        return bool(self.redis_url)


settings = Settings()
