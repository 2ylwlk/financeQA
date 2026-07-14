import os

# 清除代理设置，避免网络请求被代理干扰
os.environ.pop('HTTP_PROXY', None)
os.environ.pop('HTTPS_PROXY', None)
os.environ.pop('http_proxy', None)
os.environ.pop('https_proxy', None)

from langchain_community.vectorstores import FAISS
from langchain.docstore.document import Document
from typing import List, Optional, Dict, Any
import os
import json

from app.core.embeddings import embedding_service
from app.core.text_chunker import create_chunker, CHUNKING_STRATEGIES, BaseChunker
from app.core.retrieval_strategies import (
    create_retrieval_strategy,
    TopKRetrieval,
    RetrievalResult,
    RETRIEVAL_STRATEGIES
)
from app.config import get_settings

settings = get_settings()


class VectorStoreService:
    """
    向量存储服务

    支持：
    - 分块策略：semantic（语义段落）, sliding_window（滑动窗口）
    - 检索策略：top_k（TopK检索）, similarity_threshold（阈值过滤）, reranking（两阶段排序）
    - 持久化存储
    """

    def __init__(self):
        self.embeddings = embedding_service.get_embeddings()
        self.vector_store = None
        self.chunking_strategy = "semantic"  # 默认语义分块
        self.retrieval_strategy = "top_k"    # 默认 TopK 检索
        self._retriever = None
        self.load_or_create()

    def load_or_create(self):
        """加载或创建向量数据库"""
        if os.path.exists(settings.VECTOR_DB_PATH):
            try:
                self.vector_store = FAISS.load_local(
                    settings.VECTOR_DB_PATH,
                    self.embeddings,
                    allow_dangerous_deserialization=True
                )
                print(f"[OK] 向量库加载成功: {settings.VECTOR_DB_PATH}")
            except Exception as e:
                print(f"加载向量库失败: {e}，创建新的向量库")
                self._create_empty_store()
        else:
            self._create_empty_store()

    def _create_empty_store(self):
        """创建空的向量库"""
        dummy_doc = Document(page_content="初始化文档", metadata={"source": "init"})
        self.vector_store = FAISS.from_documents([dummy_doc], self.embeddings)
        self.save()
        print("[OK] 新的向量库创建成功")

    def set_chunking_strategy(self, strategy: str, **kwargs):
        """设置分块策略"""
        if strategy.lower() not in CHUNKING_STRATEGIES:
            raise ValueError(
                f"Unknown chunking strategy: {strategy}. "
                f"Available: {list(CHUNKING_STRATEGIES.keys())}"
            )
        self.chunking_strategy = strategy.lower()
        print(f"[OK] 分块策略已更新: {self.chunking_strategy}")

    def set_retrieval_strategy(self, strategy: str, **kwargs):
        """设置检索策略"""
        if strategy.lower() not in RETRIEVAL_STRATEGIES:
            raise ValueError(
                f"Unknown retrieval strategy: {strategy}. "
                f"Available: {list(RETRIEVAL_STRATEGIES.keys())}"
            )
        self.retrieval_strategy = strategy.lower()
        # 重置检索器
        self._retriever = None
        print(f"[OK] 检索策略已更新: {self.retrieval_strategy}")

    def _get_retriever(self):
        """获取当前检索策略的检索器"""
        if self._retriever is None:
            self._retriever = create_retrieval_strategy(self.retrieval_strategy)
        return self._retriever

    def add_documents(
        self,
        documents: List[Document],
        chunking_strategy: Optional[str] = None,
        **chunk_kwargs
    ) -> int:
        """
        添加文档到向量库

        Args:
            documents: 原始文档列表
            chunking_strategy: 分块策略，默认使用 self.chunking_strategy
            **chunk_kwargs: 分块器参数

        Returns:
            添加的 chunk 数量
        """
        strategy = chunking_strategy or self.chunking_strategy

        # 如果文档是长文档，先进行分块
        if strategy != "none":
            chunker = create_chunker(strategy, **chunk_kwargs)
            chunks = []
            for doc in documents:
                # 对每个文档进行分块，保留原始 metadata
                doc_chunks = chunker.split(doc.page_content, doc.metadata)
                chunks.extend(doc_chunks)
        else:
            chunks = documents

        print(f"[DEBUG] 分块完成，共 {len(chunks)} 个 chunks")

        # 批量添加到向量库
        batch_size = 10

        if self.vector_store is None:
            first_batch = chunks[:batch_size]
            self.vector_store = FAISS.from_documents(first_batch, self.embeddings)
            chunks = chunks[batch_size:]

        for i in range(0, len(chunks), batch_size):
            batch = chunks[i:i + batch_size]
            self.vector_store.add_documents(batch)
            print(f"已处理 {min(i + batch_size, len(chunks))}/{len(chunks)} 个文档切片")

        self.save()
        return len(chunks)

    def add_texts(
        self,
        texts: List[str],
        metadatas: Optional[List[Dict[str, Any]]] = None,
        chunking_strategy: Optional[str] = None,
        **chunk_kwargs
    ) -> int:
        """
        添加文本到向量库（便捷方法）

        Args:
            texts: 文本列表
            metadatas: 元数据列表
            chunking_strategy: 分块策略
            **chunk_kwargs: 分块器参数

        Returns:
            添加的 chunk 数量
        """
        documents = [
            Document(page_content=text, metadata=metadata or {})
            for text, metadata in zip(texts, metadatas or [{}] * len(texts))
        ]
        return self.add_documents(documents, chunking_strategy, **chunk_kwargs)

    def similarity_search(
        self,
        query: str,
        k: Optional[int] = None,
        strategy: Optional[str] = None,
        **kwargs
    ) -> List[Document]:
        """
        检索相关文档

        Args:
            query: 查询文本
            k: 返回数量（仅 top_k 策略生效）
            strategy: 检索策略，默认使用 self.retrieval_strategy
            **kwargs: 其他检索参数

        Returns:
            相关文档列表
        """
        if self.vector_store is None:
            return []

        retrieval_strategy = strategy or self.retrieval_strategy

        # 如果指定了不同策略，创建临时检索器
        if retrieval_strategy != self.retrieval_strategy:
            retriever = create_retrieval_strategy(retrieval_strategy, **kwargs)
        else:
            retriever = self._get_retriever()

        # 根据检索策略类型设置 k 参数
        if k is not None:
            if hasattr(retriever, 'k'):
                retriever.k = k
            elif hasattr(retriever, 'rerank_k'):
                retriever.rerank_k = k

        result = retriever.retrieve(query, self.vector_store)

        print(f"[DEBUG] 检索策略: {result.method}, 返回 {len(result.documents)} 个结果")

        return result.documents

    def similarity_search_with_score(
        self,
        query: str,
        k: int = 4,
        strategy: Optional[str] = None,
        **kwargs
    ) -> List[tuple]:
        """
        检索相关文档（带分数）

        Returns:
            List of (Document, score) tuples
        """
        if self.vector_store is None:
            return []

        retrieval_strategy = strategy or self.retrieval_strategy

        if retrieval_strategy != self.retrieval_strategy:
            retriever = create_retrieval_strategy(retrieval_strategy, **kwargs)
        else:
            retriever = self._get_retriever()

        result = retriever.retrieve(query, self.vector_store)

        # 格式转换为 (doc, score) 元组
        return list(zip(result.documents, result.scores))

    def retrieve_with_strategy(
        self,
        query: str,
        strategy: str,
        **kwargs
    ) -> RetrievalResult:
        """
        使用指定检索策略检索

        Args:
            query: 查询文本
            strategy: 检索策略名称
            **kwargs: 检索器参数

        Returns:
            RetrievalResult 对象
        """
        if self.vector_store is None:
            return RetrievalResult(documents=[], scores=[], method=strategy)

        retriever = create_retrieval_strategy(strategy, **kwargs)
        return retriever.retrieve(query, self.vector_store)

    def get_retrieval_stats(self) -> Dict[str, Any]:
        """获取检索统计信息"""
        if self.vector_store is None:
            return {}

        return {
            "total_documents": self.vector_store.index.ntotal,
            "dimension": self.vector_store.index.d,
            "chunking_strategy": self.chunking_strategy,
            "retrieval_strategy": self.retrieval_strategy,
            "available_strategies": {
                "chunking": list(CHUNKING_STRATEGIES.keys()),
                "retrieval": list(RETRIEVAL_STRATEGIES.keys())
            }
        }

    def save(self):
        """保存向量库"""
        if self.vector_store is None:
            return

        os.makedirs(settings.VECTOR_DB_PATH, exist_ok=True)
        self.vector_store.save_local(settings.VECTOR_DB_PATH)

        # 保存分块和检索策略配置
        config_path = os.path.join(settings.VECTOR_DB_PATH, "config.json")
        config = {
            "chunking_strategy": self.chunking_strategy,
            "retrieval_strategy": self.retrieval_strategy
        }
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)

        print(f"[OK] 向量库已保存: {settings.VECTOR_DB_PATH}")

    def load_config(self):
        """加载配置"""
        config_path = os.path.join(settings.VECTOR_DB_PATH, "config.json")
        if os.path.exists(config_path):
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                self.chunking_strategy = config.get("chunking_strategy", "semantic")
                self.retrieval_strategy = config.get("retrieval_strategy", "top_k")
                print(f"[OK] 配置已加载: chunking={self.chunking_strategy}, retrieval={self.retrieval_strategy}")
            except Exception as e:
                print(f"[WARNING] 配置加载失败: {e}")

    def rebuild_index_from_documents(self, documents: List[Document]) -> int:
        """
        从文档列表重建整个向量库索引

        用于：
        1. 初始化时构建索引
        2. 删除文档后重建索引

        Args:
            documents: 文档列表

        Returns:
            chunk 数量
        """
        if not documents:
            print("[WARNING] 重建索引：文档列表为空")
            self._create_empty_store()
            return 0

        print(f"[INFO] 重建向量库索引，共 {len(documents)} 个文档...")

        # 重建前清空旧数据
        self.vector_store = None

        # 分批添加
        batch_size = 10
        all_chunks = []

        chunker = create_chunker(self.chunking_strategy)

        for doc in documents:
            chunks = chunker.split(doc.page_content, doc.metadata)
            all_chunks.extend(chunks)

        print(f"[DEBUG] 分块完成，共 {len(all_chunks)} 个 chunks")

        if not all_chunks:
            self._create_empty_store()
            return 0

        # 创建新的向量库
        self.vector_store = FAISS.from_documents(all_chunks[:batch_size], self.embeddings)
        all_chunks = all_chunks[batch_size:]

        for i in range(0, len(all_chunks), batch_size):
            batch = all_chunks[i:i + batch_size]
            self.vector_store.add_documents(batch)
            print(f"已处理 {min(i + batch_size, len(all_chunks))}/{len(all_chunks)} 个 chunks")

        self.save()
        print(f"[OK] 索引重建完成，共 {len(all_chunks)} 个 chunks")

        return len(all_chunks) + batch_size

    def delete_all_and_rebuild(self):
        """删除所有向量并重建空索引"""
        print("[INFO] 删除所有向量，重建空索引...")
        self._create_empty_store()


# 全局向量存储服务实例
vector_store_service = VectorStoreService()

# 兼容性别名
VectorStore = VectorStoreService
