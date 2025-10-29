from pydantic_settings import BaseSettings
from pydantic import Field, ConfigDict, field_validator
from typing import List


class Settings(BaseSettings):
    model_config = ConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )

    # Database settings
    mongodb_uri: str = Field(..., env="MONGODB_URI")
    database_name: str = Field("app_db", env="DATABASE_NAME")

    # Server settings
    debug: bool = Field(False, env="DEBUG")
    cors_origins: List[str] = Field(default_factory=lambda: ["*"], env="CORS_ORIGINS")

    @field_validator('mongodb_uri')
    @classmethod
    def validate_mongodb_uri(cls, v):
        if not v.startswith(('mongodb://', 'mongodb+srv://')):
            raise ValueError('MongoDB URI must start with mongodb:// or mongodb+srv://')
        return v


settings = Settings()

