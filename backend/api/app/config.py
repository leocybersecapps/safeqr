from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False, extra="ignore")

    redis_url: str = "redis://redis:6379/0"

    google_safe_browsing_api_key: str | None = None
    virustotal_api_key: str | None = None
    urlscan_api_key: str | None = None

    firebase_project_id: str | None = None
    firebase_app_check_enabled: bool = False

    cache_ttl_malicious: int = 604800
    cache_ttl_suspicious: int = 21600
    cache_ttl_clean: int = 86400
    cache_ttl_unknown: int = 3600

    upstream_timeout: float = 5.0
    log_level: str = "INFO"
    expose_docs: bool = False


settings = Settings()
