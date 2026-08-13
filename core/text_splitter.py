"""
文本切分器模块
负责将长文档切分成适合检索的小块
"""

import logging
from typing import List
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TextSplitter:
    """
    文本切分器类
    使用递归字符切分器，按优先级尝试不同的分隔符
    """
    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50):
        """
        初始化文本切分器
        Args:
            chunk_size: 每个文本块的最大字符数，默认 500
            chunk_overlap: 相邻块之间的重叠字符数，默认 50
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        # 创建递归字符切分器
        # separators 按优先级排列：先尝试按段落切分，再按句子，再按词
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", "。", "！", "？", "；", "，", " ", ""],
            # 分隔符说明：
            # "\n\n" - 双换行（段落分隔）
            # "\n" - 单换行（行分隔）
            # "。" "！" "？" "；" - 中文句子结束符
            # "，" - 中文逗号（短句分隔）
            # " " - 空格（词分隔）
            # "" - 空字符串（最后手段，按字符切分）
        )
        logger.info(f"文本切分器初始化: chunk_size={chunk_size}, chunk_overlap={chunk_overlap}")

    def split_documents(self, documents: List[Document]) -> List[Document]:
        """
        切分文档列表
        Args:
            documents: Document 对象列表（来自 DocumentLoader）
        Returns:
            切分后的 Document 对象列表
        """
        try:
            split_docs = self.splitter.split_documents(documents)
            logger.info(f"文档切分完成: {len(documents)} 个文档 -> {len(split_docs)} 个块")
            return split_docs
        except Exception as e:
            logger.error(f"文档切分失败: {e}")
            return []

    def split_text(self, text: str) -> List[str]:
        """
        切分纯文本
        Args:
            text: 要切分的文本字符串
        Returns:
            切分后的文本块列表
        """
        try:
            split_texts = self.splitter.split_text(text)
            logger.info(f"文本切分完成: 生成 {len(split_texts)} 个块")
            return split_texts
        except Exception as e:
            logger.error(f"文本切分失败: {e}")
            return []

    def get_splitter_info(self) -> dict:
        """
        获取切分器信息
        Returns:
            包含切分器配置信息的字典
        """
        return {
            "chunk_size": self.chunk_size,
            "chunk_overlap": self.chunk_overlap,
            "separators": ["\\n\\n", "\\n", "。", "！", "？", "；", "，", " ", ""]
        }