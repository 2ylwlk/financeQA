"""
数据库初始化脚本
运行方式：从项目根目录执行 python data/init_db.py
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import engine, Base
from app.models import User, Conversation, Message, KnowledgeDocument
from app.utils.security import get_password_hash
from sqlalchemy.orm import Session


def init_database():
    """初始化数据库"""
    print("创建数据库表...")
    Base.metadata.create_all(bind=engine)
    print("数据库表创建成功！")

    # 迁移：为 knowledge_documents 表添加 category 列（如不存在）
    from sqlalchemy import text, inspect
    inspector = inspect(engine)
    columns = [col['name'] for col in inspector.get_columns('knowledge_documents')]
    if 'category' not in columns:
        with engine.connect() as conn:
            conn.execute(text("ALTER TABLE knowledge_documents ADD COLUMN category VARCHAR(50) DEFAULT 'other'"))
            conn.commit()
        print("已添加 knowledge_documents.category 列")

    with Session(engine) as db:
        admin = db.query(User).filter(User.username == "admin").first()
        if not admin:
            admin = User(
                username="admin",
                email="admin@example.com",
                hashed_password=get_password_hash("admin123"),
                is_admin=True
            )
            db.add(admin)
            db.commit()
            print("默认管理员账户创建成功！")
            print("用户名: admin")
            print("密码: admin123")
        else:
            print("管理员账户已存在")


if __name__ == "__main__":
    init_database()
