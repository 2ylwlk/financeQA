"""
语义文本分块模块

分块策略：
1. 语义段落分块 (SemanticChunker) - 主策略，按自然段落切分，保留语义完整性
2. 滑动窗口分块 (SlidingWindowChunker) - 辅助策略，对长段落二次切分，保留上下文

组合策略：先语义分块，对过长段落自动使用滑动窗口二次切分
"""

from langchain.docstore.document import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter
from typing import List, Dict, Any, Optional, Callable
import re


class BaseChunker:
    """分块器基类"""

    def split(self, text: str, metadata: dict = None) -> List[Document]:
        raise NotImplementedError


class SemanticChunker(BaseChunker):
    """
    语义段落分块器（主策略）

    核心思想：
    1. 先按自然段落分割（双换行或特定段落标记）
    2. 将段落组合成块，保持语义完整性
    3. 避免在句子中间切断
    4. 对超长段落使用滑动窗口二次切分
    """

    def __init__(
        self,
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
        max_paragraph_length: int = 2000
    ):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.max_paragraph_length = max_paragraph_length

    def _split_into_paragraphs(self, text: str) -> List[str]:
        """按自然段落分割"""
        paragraphs = re.split(r'\n\n+|\r\n\r\n+', text)
        return [p.strip() for p in paragraphs if p.strip()]

    def _calculate_text_length(self, text: str) -> int:
        """计算文本长度（按字符计算，适合中文）"""
        return len(text)

    def _create_chunk(self, paragraphs: List[str], metadata: dict) -> Document:
        """创建文档块"""
        content = '\n\n'.join(paragraphs)
        return Document(
            page_content=content,
            metadata={
                **metadata,
                "chunking_strategy": "semantic"
            }
        )

    def split(self, text: str, metadata: dict = None) -> List[Document]:
        base_metadata = metadata or {}
        paragraphs = self._split_into_paragraphs(text)

        if not paragraphs:
            return []

        chunks = []
        chunk_index = 0

        for para in paragraphs:
            para_length = self._calculate_text_length(para)

            # 普通段落：直接处理
            if para_length <= self.max_paragraph_length:
                # 检查加入当前段落是否超过大小限制
                if chunks and self._calculate_text_length(chunks[-1].page_content) + para_length + 2 <= self.chunk_size:
                    # 合并到上一个 chunk
                    chunks[-1].page_content += '\n\n' + para
                    # 更新元数据
                    if 'paragraph_count' in chunks[-1].metadata:
                        chunks[-1].metadata['paragraph_count'] += 1
                    else:
                        chunks[-1].metadata['paragraph_count'] = 2
                else:
                    # 创建新 chunk
                    chunks.append(self._create_chunk([para], {
                        **base_metadata,
                        "chunk_index": chunk_index,
                        "paragraph_count": 1
                    }))
                    chunk_index += 1

            else:
                # 长段落：使用滑动窗口二次切分
                long_para_chunks = self._sliding_window_split(para, base_metadata, chunk_index)
                chunks.extend(long_para_chunks)
                chunk_index += len(long_para_chunks)

        # 更新总块数和 chunk 边界
        total = len(chunks)
        for i, chunk in enumerate(chunks):
            chunk.metadata["chunk_index"] = i
            chunk.metadata["total_chunks"] = total

        return chunks

    def _sliding_window_split(
        self,
        text: str,
        metadata: dict,
        start_index: int
    ) -> List[Document]:
        """
        滑动窗口切分长段落

        在句子边界处断开，保留重叠上下文
        """
        # 按句子分割
        sentence_separators = ['。', '！', '？', '；', '\n']
        sentences = []
        current = ""

        for char in text:
            current += char
            if char in sentence_separators:
                sentences.append(current.strip())
                current = ""

        if current.strip():
            sentences.append(current.strip())

        if not sentences:
            sentences = [text]

        chunks = []
        current_sentences = []
        current_length = 0
        step = self.chunk_size - self.chunk_overlap  # 步长

        for i, sentence in enumerate(sentences):
            sentence_length = self._calculate_text_length(sentence)

            # 如果加上当前句子会超出窗口大小
            if current_length + sentence_length > self.chunk_size and current_sentences:
                # 保存当前 chunk
                content = ''.join(current_sentences)
                chunks.append(Document(
                    page_content=content,
                    metadata={
                        **metadata,
                        "chunk_index": start_index + len(chunks),
                        "chunking_strategy": "semantic_sliding_window",
                        "is_split_from_long_paragraph": True
                    }
                ))

                # 滑动窗口：保留重叠部分
                overlap_count = max(1, self.chunk_overlap // 100)
                overlap_sentences = current_sentences[-overlap_count:]
                current_sentences = overlap_sentences + [sentence]
                current_length = sum(self._calculate_text_length(s) for s in current_sentences)
            else:
                current_sentences.append(sentence)
                current_length += sentence_length

        # 保存最后一个 chunk
        if current_sentences:
            content = ''.join(current_sentences)
            chunks.append(Document(
                page_content=content,
                metadata={
                    **metadata,
                    "chunk_index": start_index + len(chunks),
                    "chunking_strategy": "semantic_sliding_window",
                    "is_split_from_long_paragraph": True
                }
            ))

        return chunks


class SlidingWindowChunker(BaseChunker):
    """
    滑动窗口分块器（辅助策略）

    使用固定大小的窗口在文本上滑动切分：
    - 窗口大小：chunk_size
    - 步长：chunk_size - overlap
    - 适合需要保留跨块上下文的场景

    建议用于：对已有段落再次切分，或处理无明显段落结构的文本
    """

    def __init__(
        self,
        chunk_size: int = 800,
        chunk_overlap: int = 200
    ):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def _split_by_sentences(self, text: str) -> List[str]:
        """按句子分割"""
        sentence_separators = ['。', '！', '？', '；', '\n']
        sentences = []
        current = ""

        for char in text:
            current += char
            if char in sentence_separators:
                sentences.append(current.strip())
                current = ""

        if current.strip():
            sentences.append(current.strip())

        return [s for s in sentences if s]

    def split(self, text: str, metadata: dict = None) -> List[Document]:
        base_metadata = metadata or {}

        # 先按句子分割
        sentences = self._split_by_sentences(text)

        if not sentences:
            return []

        chunks = []
        step = max(1, (self.chunk_size - self.chunk_overlap) // 100)  # 按句子数估算步长
        i = 0
        chunk_index = 0

        while i < len(sentences):
            # 收集句子直到填满窗口
            window_sentences = []
            window_length = 0

            while i < len(sentences) and window_length < self.chunk_size:
                sent_len = self._calculate_text_length(sentences[i])
                if window_sentences and window_length + sent_len + 1 > self.chunk_size:
                    break
                window_sentences.append(sentences[i])
                window_length += sent_len + 1
                i += 1

            # 创建 chunk
            content = ''.join(window_sentences)
            if not content.endswith(('。', '！', '？', '；', '\n')):
                content += '。'

            chunks.append(Document(
                page_content=content,
                metadata={
                    **base_metadata,
                    "chunk_index": chunk_index,
                    "total_chunks": 0,  # 稍后更新
                    "chunking_strategy": "sliding_window",
                    "window_size": self.chunk_size,
                    "window_overlap": self.chunk_overlap,
                    "start_sentence": i - len(window_sentences),
                    "end_sentence": i - 1
                }
            ))

            chunk_index += 1

            # 滑动：不是简单跳到下一个句子，而是按步长滑动
            if i < len(sentences):
                i = max(i, i - len(window_sentences) + step)

        # 更新总块数
        total = len(chunks)
        for chunk in chunks:
            chunk.metadata["total_chunks"] = total

        return chunks

    def _calculate_text_length(self, text: str) -> int:
        """计算文本长度"""
        return len(text)


# 分块策略注册表
CHUNKING_STRATEGIES = {
    "semantic": SemanticChunker,
    "sliding_window": SlidingWindowChunker
}


def create_chunker(strategy: str = "semantic", **kwargs) -> BaseChunker:
    """创建分块器工厂函数"""
    chunker_class = CHUNKING_STRATEGIES.get(strategy.lower())
    if not chunker_class:
        raise ValueError(
            f"Unknown chunking strategy: {strategy}. "
            f"Available: {list(CHUNKING_STRATEGIES.keys())}"
        )
    return chunker_class(**kwargs)
