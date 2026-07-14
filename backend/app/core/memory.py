"""
对话记忆服务

支持对话历史的持久化存储，从数据库加载历史消息到内存。
"""
from langchain.memory import ConversationBufferWindowMemory
from langchain.schema import HumanMessage, AIMessage, SystemMessage
from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.conversation import Message, Conversation


class MemoryService:
    """
    对话记忆服务

    - 内存层：ConversationBufferWindowMemory（短期记忆，窗口内最近 k 条）
    - 持久层：从数据库的 messages 表加载历史
    """

    def __init__(self):
        # 内存中的短期记忆: {conversation_id: ConversationBufferWindowMemory}
        self.memories: Dict[int, ConversationBufferWindowMemory] = {}

    def get_memory(self, conversation_id: int, k: int = 5) -> ConversationBufferWindowMemory:
        """
        获取或创建对话记忆

        首次获取时从数据库加载历史消息，并初始化内存窗口
        """
        if conversation_id not in self.memories:
            # 创建内存记忆
            memory = ConversationBufferWindowMemory(
                k=k,
                return_messages=True,
                memory_key="chat_history"
            )

            # 从数据库加载历史消息填充到内存
            self._load_history_from_db(conversation_id, memory, k)

            self.memories[conversation_id] = memory

        return self.memories[conversation_id]

    def _load_history_from_db(
        self,
        conversation_id: int,
        memory: ConversationBufferWindowMemory,
        k: int
    ):
        """从数据库加载历史消息到内存"""
        db = SessionLocal()
        try:
            # 查询该对话的所有消息，按时间正序
            messages = db.query(Message).filter(
                Message.conversation_id == conversation_id
            ).order_by(Message.created_at.asc()).all()

            if not messages:
                return

            # 将数据库消息转换为 LangChain 消息格式
            lc_messages = []
            for msg in messages:
                if msg.role == "user":
                    lc_messages.append(HumanMessage(content=msg.content))
                elif msg.role == "assistant":
                    lc_messages.append(AIMessage(content=msg.content))
                elif msg.role == "system":
                    lc_messages.append(SystemMessage(content=msg.content))

            # 只保留最近 k 条消息到内存（模拟窗口）
            # 但实际上我们加载全部历史，因为内存管理由 ConversationBufferWindowMemory 处理
            # 这里加载全部是为了让 Agent 能看到完整上下文
            for msg in lc_messages:
                memory.chat_memory.add_message(msg)

            print(f"[DEBUG] Memory: 已从数据库加载 {len(messages)} 条历史消息到 conversation_id={conversation_id}")

        except Exception as e:
            print(f"[ERROR] Memory: 加载历史消息失败: {e}")
        finally:
            db.close()

    def save_message(self, conversation_id: int, role: str, content: str):
        """保存单条消息到数据库（持久化）"""
        db = SessionLocal()
        try:
            message = Message(
                conversation_id=conversation_id,
                role=role,
                content=content
            )
            db.add(message)
            db.commit()
            print(f"[DEBUG] Memory: 已保存消息 conversation_id={conversation_id}, role={role}")

            # 同时更新内存（如果有的话）
            if conversation_id in self.memories:
                memory = self.memories[conversation_id]
                if role == "user":
                    memory.chat_memory.add_user_message(content)
                elif role == "assistant":
                    memory.chat_memory.add_ai_message(content)

        except Exception as e:
            print(f"[ERROR] Memory: 保存消息失败: {e}")
        finally:
            db.close()

    def clear_memory(self, conversation_id: int):
        """清除对话记忆（只清内存，不清数据库）"""
        if conversation_id in self.memories:
            del self.memories[conversation_id]
            print(f"[DEBUG] Memory: 已清除内存 conversation_id={conversation_id}")

    def clear_memory_and_db(self, conversation_id: int):
        """清除对话记忆（同时清内存和数据库）"""
        # 先清数据库
        db = SessionLocal()
        try:
            db.query(Message).filter(
                Message.conversation_id == conversation_id
            ).delete()
            db.commit()
            print(f"[DEBUG] Memory: 已清空数据库 messages conversation_id={conversation_id}")
        except Exception as e:
            print(f"[ERROR] Memory: 清空数据库消息失败: {e}")
        finally:
            db.close()

        # 再清内存
        self.clear_memory(conversation_id)


memory_service = MemoryService()
