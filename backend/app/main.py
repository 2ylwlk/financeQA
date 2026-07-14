from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import auth, chat, admin, learning
from app.api.news import router as news_router
from app.database import engine, Base, SessionLocal
from contextlib import asynccontextmanager

# 创建数据库表
Base.metadata.create_all(bind=engine)

# 自动迁移：添加新列（如不存在）
def _run_migrations():
    from sqlalchemy import text, inspect
    try:
        inspector = inspect(engine)
        columns = [col['name'] for col in inspector.get_columns('knowledge_documents')]
        if 'category' not in columns:
            with engine.connect() as conn:
                conn.execute(text("ALTER TABLE knowledge_documents ADD COLUMN category VARCHAR(50) DEFAULT 'other'"))
                conn.commit()
    except Exception:
        pass  # 表可能不存在，忽略

_run_migrations()

# 初始化数据
@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时初始化数据
    db = SessionLocal()
    try:
        # 移除新闻初始化，改为使用实时获取
        pass
    finally:
        db.close()
    yield
    # 关闭时的清理工作

app = FastAPI(
    title="金融知识科普智能问答系统",
    description="基于大模型和RAG的金融知识问答平台（用户端+管理端）",
    version="1.0.0",
    lifespan=lifespan
)

# CORS配置 - 允许前端开发服务器访问
# 注意：开发环境使用宽松配置，生产环境需要限制具体域名
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://localhost:8000", "http://127.0.0.1:5173", "http://127.0.0.1:5174", "http://127.0.0.1:8000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# 用户端路由（前缀 /api/user）
app.include_router(auth.router, prefix="/api/user", tags=["用户端-认证"])
app.include_router(chat.router, prefix="/api/user", tags=["用户端-对话"])
app.include_router(news_router, prefix="/api/user", tags=["用户端-新闻"])
app.include_router(learning.router, prefix="/api/user", tags=["用户端-学习"])

# 通用API路由（前缀 /api）
app.include_router(news_router, prefix="/api", tags=["新闻API"])

# 管理端路由（前缀 /api/admin）
app.include_router(admin.router, prefix="/api/admin", tags=["管理端"])


@app.get("/", tags=["系统"])
def root():
    return {
        "message": "金融知识科普智能问答系统 API",
        "version": "1.0.0",
        "services": {
            "user": "/api/user",
            "admin": "/api/admin"
        },
        "docs": "/docs"
    }


@app.get("/health", tags=["系统"])
def health_check():
    return {"status": "healthy"}
