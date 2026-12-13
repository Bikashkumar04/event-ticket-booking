from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str
    jwt_secret: str = Field(min_length=32)
    token_lifetime_minutes: int = Field(default=60, gt=0)
    frontend_origin: str = "http://localhost:5173"
