import os
from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    PROJECT_NAME: str = "Inner QA System"
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = "yoursecretkeyhere"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    
    # MySQL
    MYSQL_HOST: str = "localhost"
    MYSQL_USER: str = "root"
    MYSQL_PASSWORD: str = "12345678"
    MYSQL_DATABASE: str = "innerQaSystem"
    
    @property
    def SQLALCHEMY_DATABASE_URI(self) -> str:
        return f"mysql+pymysql://{self.MYSQL_USER}:{self.MYSQL_PASSWORD}@{self.MYSQL_HOST}/{self.MYSQL_DATABASE}"

    # Milvus
    MILVUS_HOST: str = "localhost"
    MILVUS_PORT: int = 19530
    MILVUS_DB: str = "itcast"
    MILVUS_COLLECTION: str = "innerQA"

    # DashScope (Qwen)
    DASHSCOPE_API_KEY: str = "sk-1dd009001f6a4b388dec36857e8f1c1a"
    DEFAULT_MODEL: str = "qwen-max"

    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
