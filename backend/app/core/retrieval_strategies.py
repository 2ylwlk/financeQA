"""
检索策略模块

1. TopK 检索 (TopKRetrieval) - 直接返回最相似的 K 个结果
2. 相似度阈值过滤 (SimilarityThresholdRetrieval) - 只返回超过阈值的结果

"""

from langchain.docstore.document import Document
from langchain_community.vectorstores import FAISS
from typing import List, Dict, Any, Optional
import numpy as np
from dataclasses import dataclass
from enum import Enum


@dataclass
class RetrievalResult:
    """检索结果封装"""
    documents: List[Document]
    scores: List[float]
    method: str

    def __post_init__(self):
        if len(self.documents) != len(self.scores):
            raise ValueError("Documents and scores must have the same length")


class RetrievalStrategy(Enum):
    """检索策略枚举"""
    TOP_K = "top_k"
    SIMILARITY_THRESHOLD = "similarity_threshold"
    RERANKING = "reranking"


class BaseRetrievalStrategy:
    """检索策略基类"""

    def __init__(self, name: str):
        self.name = name

    def retrieve(
        self,
        query: str,
        vector_store: FAISS,
        **kwargs
    ) -> RetrievalResult:
        raise NotImplementedError


class TopKRetrieval(BaseRetrievalStrategy):
    """
    TopK 检索策略

    直接返回向量数据库中与查询最相似的 K 个文档。
    简单高效，是默认的检索方式。
    """

    def __init__(self, k: int = 4, score_threshold: Optional[float] = None):
        super().__init__("top_k")
        self.k = k
        self.score_threshold = score_threshold

    def retrieve(
        self,
        query: str,
        vector_store: FAISS,
        **kwargs
    ) -> RetrievalResult:
        docs_with_scores = vector_store.similarity_search_with_score(query, k=self.k + 10)

        if not docs_with_scores:
            return RetrievalResult(documents=[], scores=[], method=self.name)

        documents = []
        scores = []

        for doc, score in docs_with_scores:
            if self.score_threshold is not None:
                if score > self.score_threshold:
                    continue

            documents.append(doc)
            scores.append(float(score))

            if len(documents) >= self.k:
                break

        return RetrievalResult(
            documents=documents,
            scores=scores,
            method=self.name
        )


class SimilarityThresholdRetrieval(BaseRetrievalStrategy):
    """
    相似度阈值过滤检索策略

    只返回相似度分数超过指定阈值的文档，
    避免返回低质量的检索结果。
    """

    def __init__(self, threshold: float = 0.5, max_results: int = 10):
        super().__init__("similarity_threshold")
        self.threshold = threshold
        self.max_results = max_results

    def retrieve(
        self,
        query: str,
        vector_store: FAISS,
        **kwargs
    ) -> RetrievalResult:
        docs_with_scores = vector_store.similarity_search_with_score(query, k=self.max_results * 2)

        if not docs_with_scores:
            return RetrievalResult(documents=[], scores=[], method=self.name)

        filtered_docs = []
        filtered_scores = []

        for doc, score in docs_with_scores:
            # score 是距离（越小越相似）
            # 将距离转换为相似度：(1 / (1 + score))
            similarity = 1 / (1 + score)

            if similarity >= self.threshold:
                filtered_docs.append(doc)
                filtered_scores.append(float(similarity))

            if len(filtered_docs) >= self.max_results:
                break

        return RetrievalResult(
            documents=filtered_docs,
            scores=filtered_scores,
            method=self.name
        )


class ReRankingRetrieval(BaseRetrievalStrategy):
    """
    Re-ranking 两阶段检索策略（已弃用，保留接口兼容）
    """

    def __init__(self, recall_k: int = 20, rerank_k: int = 4):
        super().__init__("reranking")
        self.recall_k = recall_k
        self.rerank_k = rerank_k

    def retrieve(self, query: str, vector_store: FAISS, **kwargs) -> RetrievalResult:
        # 退化为 TopK 检索
        docs = vector_store.similarity_search(query, k=self.rerank_k)
        return RetrievalResult(
            documents=docs,
            scores=[0.0] * len(docs),
            method=self.name
        )


# 策略注册表
RETRIEVAL_STRATEGIES = {
    "top_k": TopKRetrieval,
    "similarity_threshold": SimilarityThresholdRetrieval,
    "reranking": ReRankingRetrieval
}


def create_retrieval_strategy(
    strategy: str,
    **kwargs
) -> BaseRetrievalStrategy:
    """创建检索策略工厂函数"""
    strategy_class = RETRIEVAL_STRATEGIES.get(strategy.lower())
    if not strategy_class:
        raise ValueError(
            f"Unknown retrieval strategy: {strategy}. "
            f"Available: {list(RETRIEVAL_STRATEGIES.keys())}"
        )
    return strategy_class(**kwargs)
