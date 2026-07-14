# -*- coding: utf-8 -*-
"""
数据处理模块

支持多种格式文档的文本提取和数据清洗：
- TXT: 直接读取
- MD: 读取 + 数据清洗（去除网页噪音、导航、广告等）
- PDF: 使用 pdfplumber
- Word (.docx): 使用 python-docx
"""

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.docstore.document import Document
from typing import List, Optional, Tuple
import os
import re
import logging

logger = logging.getLogger(__name__)


class DataProcessor:
    """
    数据处理器

    支持 TXT、MD、PDF、Word 文档的文本提取、清洗和分块。
    MD 文件会经过专门的数据清洗流程，去除网页抓取的噪音内容。
    """

    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", "。", "！", "？", "；", " ", ""],
            length_function=len
        )

    def extract_text_from_file(self, file_path: str) -> Tuple[str, str]:
        """
        从文件中提取文本

        Args:
            file_path: 文件路径

        Returns:
            (完整文本, 文件类型)
        """
        _, ext = os.path.splitext(file_path)
        ext = ext.lower()

        if ext == '.txt':
            return self._extract_txt(file_path), 'txt'
        elif ext == '.md':
            raw_text = self._extract_txt(file_path)
            cleaned_text = self._clean_markdown(raw_text)
            return cleaned_text, 'md'
        elif ext == '.pdf':
            return self._extract_pdf(file_path), 'pdf'
        elif ext in ['.docx', '.doc']:
            return self._extract_docx(file_path), 'docx'
        else:
            raise ValueError(f"不支持的文件格式: {ext}，支持的格式: txt, md, pdf, docx")

    def _extract_txt(self, file_path: str) -> str:
        """提取 TXT/MD 文本"""
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()

    def _clean_markdown(self, text: str) -> str:
        """
        清洗 Markdown 文档，去除网页抓取的噪音内容。

        清洗步骤：
        1. 去除 YAML front matter
        2. 去除 Markdown 图片链接
        3. 去除网站导航链接列表
        4. 去除 URL 链接（保留链接文字）
        5. 去除免责声明、广告等模板内容
        6. 去除多余空行和空白
        """
        # 1. 去除 YAML front matter (--- ... ---)
        text = re.sub(r'^---\s*\n.*?\n---\s*\n', '', text, flags=re.DOTALL)

        # 2. 去除 Markdown 图片 ![alt](url)
        text = re.sub(r'!\[.*?\]\(.*?\)', '', text)

        # 3. 去除 Markdown 链接，保留链接文字 [text](url) -> text
        text = re.sub(r'\[([^\]]*)\]\([^\)]*\)', r'\1', text)

        # 4. 去除 Excerpt 引用块
        text = re.sub(r'>\s*##\s*Excerpt\s*\n>.*?\n\n', '', text, flags=re.DOTALL)

        # 5. 去除网站导航列表（连续的短链接行）
        # 匹配连续多行只有短文本（导航项）的段落
        lines = text.split('\n')
        cleaned_lines = []
        nav_buffer = []

        for line in lines:
            stripped = line.strip()
            # 检测导航行特征：以 - 开头且内容很短，或者是纯链接文字列表
            is_nav_line = (
                (stripped.startswith('-') and len(stripped) < 30 and not any(c in stripped for c in '。，；：')) or
                (re.match(r'^(行情中心|数据中心|首页|沪深股市)', stripped)) or
                (re.match(r'^(指数|期指|期权|个股|板块|排行|新股|基金|港股|美股|期货|外汇|黄金)', stripped) and len(stripped) < 100)
            )

            if is_nav_line:
                nav_buffer.append(line)
            else:
                # 如果之前积累了大量导航行（>=5行），丢弃它们
                if len(nav_buffer) >= 5:
                    nav_buffer = []
                else:
                    cleaned_lines.extend(nav_buffer)
                    nav_buffer = []
                cleaned_lines.append(line)

        # 处理末尾的导航缓冲
        if len(nav_buffer) < 5:
            cleaned_lines.extend(nav_buffer)

        text = '\n'.join(cleaned_lines)

        # 6. 去除常见的网页模板噪音
        noise_patterns = [
            # 东方财富网声明
            r'郑重声明：.*?风险自担。',
            r'请勿相信代客理财.*?谨防上当受骗！',
            r'郑重声明：东方财富网发布此信息.*?风险自担。',
            r'根据《证券法》规定.*?承担相应风险。.*?《东方财富社区管理规定》',
            # 评论区
            r'网友评论.*?提交评论',
            r'登录\s*\|\s*注册',
            # 分享按钮
            r'分享到：',
            # 点赞评论收藏
            r'点赞\s*\d*\s*评论\s*\d*\s*收藏',
            # 广告
            r'四大权益礼包.*?开户即送',
            # 36氪页脚
            r'本文来自微信公众号.*',
            # 更多文章推荐列表
            r'更多文章.*?(?=\n\n|\Z)',
        ]

        for pattern in noise_patterns:
            text = re.sub(pattern, '', text, flags=re.DOTALL)

        # 7. 去除 Markdown 标题符号但保留文字
        text = re.sub(r'^#{1,6}\s+', '', text, flags=re.MULTILINE)

        # 8. 去除加粗/斜体标记
        text = re.sub(r'\*\*([^*]+)\*\*', r'\1', text)
        text = re.sub(r'\*([^*]+)\*', r'\1', text)

        # 9. 去除 HTML 标签
        text = re.sub(r'<[^>]+>', '', text)

        # 10. 去除连续空行（保留最多一个空行）
        text = re.sub(r'\n{3,}', '\n\n', text)

        # 11. 去除行首尾空白
        text = '\n'.join(line.strip() for line in text.split('\n'))

        # 12. 去除过短的孤立行（通常是残留的导航碎片）
        final_lines = []
        for line in text.split('\n'):
            # 保留空行（段落分隔）和有实质内容的行（>=10字符或包含中文标点）
            if not line.strip():
                final_lines.append(line)
            elif len(line.strip()) >= 10 or re.search(r'[。！？；：，]', line):
                final_lines.append(line)

        text = '\n'.join(final_lines)

        # 13. 最终清理多余空行
        text = re.sub(r'\n{3,}', '\n\n', text)

        return text.strip()

    def _extract_pdf(self, file_path: str) -> str:
        """提取 PDF 文本"""
        try:
            import pdfplumber
            text_parts = []
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text_parts.append(page_text)
            return '\n\n'.join(text_parts)
        except ImportError:
            logger.warning("pdfplumber 未安装，尝试使用 PyMuPDF")
            try:
                import fitz  # PyMuPDF
                text_parts = []
                doc = fitz.open(file_path)
                for page in doc:
                    page_text = page.get_text()
                    if page_text:
                        text_parts.append(page_text)
                return '\n\n'.join(text_parts)
            except ImportError:
                raise ImportError("请安装 pdfplumber 或 PyMuPDF 来处理 PDF 文件")

    def _extract_docx(self, file_path: str) -> str:
        """提取 Word 文档文本"""
        try:
            from docx import Document
            doc = Document(file_path)
            text_parts = []
            for para in doc.paragraphs:
                if para.text.strip():
                    text_parts.append(para.text)
            return '\n\n'.join(text_parts)
        except ImportError:
            raise ImportError("请安装 python-docx 来处理 Word 文档")

    def process_file(self, file_path: str, metadata: dict = None) -> Tuple[List[Document], str]:
        """
        处理文件：提取文本 → 数据清洗 → 分块

        Args:
            file_path: 文件路径
            metadata: 元数据

        Returns:
            (chunks列表, 清洗后的文本)
        """
        text, file_type = self.extract_text_from_file(file_path)

        if not text or not text.strip():
            raise ValueError(f"文件内容为空: {file_path}")

        # 分块
        chunks = self.process_text(text, metadata or {"source": file_path})

        return chunks, text

    def process_text(self, text: str, metadata: dict = None) -> List[Document]:
        """处理文本数据"""
        chunks = self.text_splitter.split_text(text)
        documents = [
            Document(page_content=chunk, metadata=metadata or {})
            for chunk in chunks
        ]
        return documents

    def clean_text(self, text: str) -> str:
        """通用文本清洗"""
        # 移除多余空白
        text = re.sub(r'\s+', ' ', text)
        return text.strip()


# 全局实例
data_processor = DataProcessor()
