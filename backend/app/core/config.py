from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg://agrocult:agrocult@db:5432/agrocult"
    open_meteo_base_url: str = "https://api.open-meteo.com"
    alert_refresh_interval_seconds: int = 900
    enable_alert_scheduler: bool = True
    jwt_secret: str = "CHANGE-ME-IN-PRODUCTION"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
