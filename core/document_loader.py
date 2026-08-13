"""
文档加载器模块
负责加载各种格式的文档并转换为统一的 Document 对象

支持的格式：
- txt: 纯文本文件
- csv: CSV 表格文件
- pdf: PDF 文档
- docx: Word 文档
- xlsx: Excel 表格
- md: Markdown 文件
"""

import os
import logging
from typing import List, Dict, Any, Optional
from pathlib import Path
from langchain_core.documents import Document
from langchain_community.document_loaders import (
    TextLoader,
    CSVLoader,
    PyPDFLoader,
    Docx2txtLoader,
    UnstructuredExcelLoader,

)

# 配置日志
logging.basicConfig(level=logging.INFO) # 设置日志显示级别
logger = logging.getLogger(__name__)

class DocumentLoader:
    """
    文档加载器类
    """
    SUPPORTED_EXTENSIONS = {
        '.txt': 'text',
        '.csv': 'csv',
        '.pdf': 'pdf',
        '.docx': 'docx',
        '.xlsx': 'excel',
        '.md': 'text'
    }

    def __init__(self, encoding: str = 'utf-8'):
        """
        初始化文档加载器，统一文本文件编码格式
        Args:
            encoding: 文本文件编码格式，默认 utf-8
        """
        self.encoding = encoding

    def get_file_type(self, file_path: str) -> str:
        """
        获取文件类型
        Args:
            file_path: 文件路径
        Returns:
            文件类型字符串，如 'text', 'pdf', 'markdown' 等
            如果不支持，返回 'unknown'
        """
        # 获取文件扩展名并转为小写
        extension = Path(file_path).suffix.lower()
        # 从映射字典中查找类型，找不到则返回 'unknown'
        return self.SUPPORTED_EXTENSIONS.get(extension, 'unknown')

    def is_supported(self, file_path: str) -> bool:
        """
        检查文件是否支持
        Args:
            file_path: 文件路径
        Returns:
            True 支持 / False 不支持
        """
        return self.get_file_type(file_path) != 'unknown'

    def load_text_file(self, file_path: str) -> List[Document]:
        """
        加载文本文件
        Args:
            file_path: 文件路径
        Returns:
            Document 对象列表
        """
        try:
            loader = TextLoader(file_path, encoding=self.encoding)
            documents = loader.load() # 读取文件输出为列表
            for doc in documents:
                # 为每个文档添加元数据
                doc.metadata.update({
                    'source': file_path, # 文件路径
                    'file_type': 'text', # 标记文件类型
                    'file_name': Path(file_path).name # 提取文件名
                })
            logger.info(f"成功加载文本文件: {file_path}, 共 {len(documents)} 个文档")
            print("Text=", documents)
            return documents
        except Exception as e:
            logger.error(f"加载文本文件失败 {file_path}: {e}")
            return []

    def load_csv_file(self, file_path: str) -> List[Document]:
        """
        加载 CSV 文件
        Args:
            file_path: 文件路径
        Returns:
            Document 对象列表
        """
        try:
            loader = CSVLoader(file_path, encoding=self.encoding)
            documents = loader.load()
            for doc in documents:
                # 为每个文档添加元数据
                doc.metadata.update({
                    'source': file_path,
                    'file_type': 'csv',
                    'file_name': Path(file_path).name
                })
            logger.info(f"成功加载 CSV 文件: {file_path}, 共 {len(documents)} 个文档")
            print("CSV=", documents)
            return documents
        except Exception as e:
            logger.error(f"加载 CSV 文件失败 {file_path}: {e}")
            return []

    def load_pdf_file(self, file_path: str) -> List[Document]:
        """
        加载 PDF 文件
        Args:
            file_path: 文件路径
        Returns:
            Document 对象列表
        """
        try:
            loader = PyPDFLoader(file_path)
            documents = loader.load()
            for i, doc in enumerate(documents): # 依次从列表中取出并计数
                # 为每个文档添加元数据
                doc.metadata.update({
                    'source': file_path,
                    'file_type': 'pdf',
                    'file_name': Path(file_path).name,
                    'page_number': i + 1  # PDF 页码从 1 开始
                })
            logger.info(f"成功加载 PDF 文件: {file_path}, 共 {len(documents)} 个文档")
            print("PDF=", documents)
            return documents
        except Exception as e:
            logger.error(f"加载 PDF 文件失败 {file_path}: {e}")
            return []

    def load_docx_file(self, file_path: str) -> List[Document]:
        """
        加载 Word 文档
        Args:
            file_path: 文件路径
        Returns:
            Document 对象列表
        """
        try:
            loader = Docx2txtLoader(file_path)
            documents = loader.load()
            for doc in documents:
                # 为每个文档添加元数据
                doc.metadata.update({
                    'source': file_path,
                    'file_type': 'docx',
                    'file_name': Path(file_path).name
                })
            logger.info(f"成功加载 Word 文档: {file_path}, 共 {len(documents)} 个文档")
            print("Docx=", documents)
            return documents
        except Exception as e:
            logger.error(f"加载 Word 文档失败 {file_path}: {e}")
            return []

    def load_excel_file(self, file_path: str) -> List[Document]:
        """
        加载 Excel 文件
        Args:
            file_path: 文件路径
        Returns:
            Document 对象列表
        """
        try:
            loader = UnstructuredExcelLoader(file_path)
            documents = loader.load()
            for doc in documents:
                # 为每个文档添加元数据
                doc.metadata.update({
                    'source': file_path,
                    'file_type': 'excel',
                    'file_name': Path(file_path).name
                })
            logger.info(f"成功加载 Excel 文件: {file_path}, 共 {len(documents)} 个文档")
            print("Excel=", documents)
            return documents
        except Exception as e:
            logger.error(f"加载 Excel 文件失败 {file_path}: {e}")
            return []

    def load_file(self, file_path: str) -> List[Document]:
        """
        加载单个文件
        根据文件扩展名自动选择对应的加载器
        Args:
            file_path: 文件路径
        Returns:
            Document 对象列表
        Raises:
            FileNotFoundError: 文件不存在
            ValueError: 不支持的文件类型
        """
        # 检查文件是否存在
        if not os.path.exists(file_path):
            logger.error(f"文件不存在: {file_path}")
            raise FileNotFoundError(f"文件不存在: {file_path}")
        # 获取文件类型
        file_type = self.get_file_type(file_path)
        # 检查是否支持
        if not self.is_supported(file_path):
            logger.warning(f"不支持的文件类型: {file_path}, 尝试作为文本文件加载")
            # 对于不支持的类型，尝试作为文本文件加载
            return self.load_text_file(file_path)
        # 根据类型选择对应的加载器
        if file_type == 'text':
            return self.load_text_file(file_path)
        elif file_type == 'csv':
            return self.load_csv_file(file_path)
        elif file_type == 'pdf':
            return self.load_pdf_file(file_path)
        elif file_type == 'docx':
            return self.load_docx_file(file_path)
        elif file_type == 'excel':
            return self.load_excel_file(file_path)
        elif file_type == 'markdown':
            return self.load_text_file(file_path)
        else:
            # 理论上不会到这里，因为前面已经检查过了
            logger.error(f"未知的文件类型: {file_type}")
            return []

    def load_directory(self, directory_path: str,glob_pattern: str = "**/*",exclude_patterns: List[str] = None) -> List[Document]:
        """
        加载目录中的所有支持文件
        Args:
            directory_path: 目录路径
            glob_pattern: 文件匹配模式，默认 "**/*" 递归遍历
            exclude_patterns: 排除的文件模式列表
        Returns:
            Document 对象列表
        """
        if not os.path.exists(directory_path):
            logger.error(f"目录不存在: {directory_path}")
            return []
        all_documents = []
        exclude_patterns = exclude_patterns or [] # 传了None将其替换为空列表
        try:
            # 遍历目录中的所有文件
            for file_path in Path(directory_path).glob(glob_pattern):
                if file_path.is_file(): # 只处理文件，不处理子目录
                    # 检查是否需要排除
                    should_exclude = any( pattern in str(file_path) for pattern in exclude_patterns)
                    if should_exclude:
                        logger.debug(f"跳过排除的文件: {file_path}")
                        continue
                    # 检查文件类型是否支持
                    if self.is_supported(str(file_path)):
                        logger.info(f"加载文件: {file_path}")
                        documents = self.load_file(str(file_path))
                        all_documents.extend(documents)
                    else:
                        logger.debug(f"跳过不支持的文件: {file_path}")
            logger.info(f"从目录 {directory_path} 加载了 {len(all_documents)} 个文档")
            return all_documents
        except Exception as e:
            logger.error(f"加载目录失败 {directory_path}: {e}")
            return []

    def get_file_info(self, file_path: str) -> Dict[str, Any]:
        """
        获取文件信息
        Args:
            file_path: 文件路径
        Returns:
            文件信息字典
        """
        if not os.path.exists(file_path):
            return {"error": "文件不存在"}
        file_stat = os.stat(file_path)
        path_obj = Path(file_path)
        return {
            "file_name": path_obj.name,
            "file_path": str(path_obj.absolute()),
            "file_size": file_stat.st_size,
            "file_type": self.get_file_type(file_path),
            "is_supported": self.is_supported(file_path),
            "extension": path_obj.suffix.lower(),
            "created_time": file_stat.st_ctime,
            "modified_time": file_stat.st_mtime
        }