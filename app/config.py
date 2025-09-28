# app/config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    STORAGE_DIR: str = "app/static/uploads"
    S3_ENABLED: bool = False
    S3_BUCKET: str = ""
    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""
    AWS_REGION: str = "us-east-1"
    S3_ENDPOINT: str = ""  # por ej. http://localhost:9000 para MinIO

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
    }

settings = Settings()
