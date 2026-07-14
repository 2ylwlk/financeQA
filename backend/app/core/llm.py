from langchain_openai import ChatOpenAI
from app.config import get_settings
import traceback
import os
import httpx

settings = get_settings()


class LLMService:
    def __init__(self):
        try:
            print(f"正在初始化 LLM...")
            print(f"  模型: {settings.LLM_MODEL}")
            print(f"  API Base: {settings.LLM_BASE_URL}")
            print(f"  NO_PROXY: {os.environ.get('NO_PROXY', '未设置')}")
            
            # 创建 HTTP 客户端，NO_PROXY 环境变量已在 run.py 中设置
            # httpx 会自动读取 NO_PROXY 来跳过代理
            http_client = httpx.Client(
                timeout=120.0,
                verify=True
            )
            
            http_async_client = httpx.AsyncClient(
                timeout=120.0,
                verify=True
            )
            
            self.llm = ChatOpenAI(
                model=settings.LLM_MODEL,
                openai_api_key=settings.LLM_API_KEY,
                openai_api_base=settings.LLM_BASE_URL,
                temperature=0.7,
                max_tokens=8000,
                request_timeout=120,
                max_retries=3,
                http_client=http_client,
                http_async_client=http_async_client
            )
            
            print("[OK] LLM initialized successfully!")
        except Exception as e:
            print(f"[ERROR] 初始化 LLM 失败: {e}")
            print(traceback.format_exc())
            raise
    
    def get_llm(self):
        return self.llm


llm_service = LLMService()
