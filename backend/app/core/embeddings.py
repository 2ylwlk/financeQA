import os

# 清除代理设置，避免网络请求被代理干扰
os.environ.pop('HTTP_PROXY', None)
os.environ.pop('HTTPS_PROXY', None)
os.environ.pop('http_proxy', None)
os.environ.pop('https_proxy', None)

from langchain_community.embeddings import DashScopeEmbeddings
from app.config import get_settings

settings = get_settings()


class EmbeddingService:
    def __init__(self):
        print(f"正在初始化 Embedding API...")
        print(f"  模型: {settings.EMBEDDING_MODEL}")
        print(f"  使用 DashScope SDK")

        # 使用阿里云 DashScope 的专用 Embedding 类
        self.embeddings = DashScopeEmbeddings(
            model=settings.EMBEDDING_MODEL,
            dashscope_api_key=settings.EMBEDDING_API_KEY
        )

        print("[OK] Embedding API initialized successfully!")

    def get_embeddings(self):
        return self.embeddings


embedding_service = EmbeddingService()
