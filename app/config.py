"""Application configuration management."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # Application
    app_name: str = "Family Financial Dashboard"
    environment: str = "development"
    debug: bool = False
    log_level: str = "INFO"

    # Server
    host: str = "0.0.0.0"
    port: int = 8080

    # Security
    secret_key: str = "insecure-dev-key-change-in-production"
    allowed_email_domains: str = ""

    # Retirement Calculator
    retirement_calculator_path: str = "../retirement-calculator"


settings = Settings()
