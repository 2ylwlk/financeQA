from pydantic_settings import BaseSettings
from functools import lru_cache
import os

# 获取后端项目根目录
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV_FILE = os.path.join(BASE_DIR, ".env")


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str

    # Security
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # LLM API Configuration - 阿里云百炼 DeepSeek V3.2
    LLM_API_KEY: str
    LLM_BASE_URL: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    LLM_MODEL: str = "deepseek-v3.2"

    # Embedding API Configuration - 阿里云百炼 Text Embedding V4
    EMBEDDING_API_KEY: str
    EMBEDDING_MODEL: str = "text-embedding-v4"

    # Vector Store
    VECTOR_DB_PATH: str = "./data/vector_db"

    # SMTP 邮件服务配置 - QQ邮箱
    SMTP_SERVER: str = "smtp.qq.com"
    SMTP_PORT: int = 587
    SENDER_EMAIL: str = ""  # 发送者QQ邮箱
    SMTP_PASSWORD: str = ""  # QQ邮箱授权码
    SENDER_NAME: str = "金融智学平台"

    class Config:
        env_file = ENV_FILE
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings():
    return Settings()

# 全局设置实例
settings = get_settings()
