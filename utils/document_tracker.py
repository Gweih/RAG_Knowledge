"""
文档追踪器
"""

import os
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 记录文件路径
TRACKER_FILE = Path(__file__).parent.parent / 'data' / 'document_tracker.json'

class DocumentTracker:
    """文档追踪器"""
    def __init__(self):
        """初始化追踪器，确保记录文件存在"""
        self.tracker_file = TRACKER_FILE
        self._ensure_file_exists()
    def _ensure_file_exists(self):
        """确保记录文件存在"""
        if not self.tracker_file.exists():
            self._save_data([])
            logger.info(f"创建文档追踪文件: {self.tracker_file}")

    def _load_data(self) -> List[Dict]:
        """加载记录数据"""
        try:
            with open(self.tracker_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"加载文档记录失败: {e}")
            return []

    def _save_data(self, data: List[Dict]):
        """保存记录数据"""
        try:
            with open(self.tracker_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"保存文档记录失败: {e}")

    def track_upload(self, collection_name: str, file_name: str,
                     file_path: str, chunks: int):
        """
        记录文档上传
        Args:
            collection_name: 集合名称
            file_name: 文件名
            file_path: 文件路径
            chunks: 切分块数
        """
        data = self._load_data()
        record = {
            "collection_name": collection_name,
            "file_name": file_name,
            "file_path": file_path,
            "chunks": chunks,
            "upload_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        data.append(record)
        self._save_data(data)
        logger.info(f"记录文档上传: {file_name} -> {collection_name}")

    def get_all_documents(self) -> List[Dict]:
        """获取所有文档记录"""
        return self._load_data()

    def get_documents_by_collection(self, collection_name: str) -> List[Dict]:
        """获取某个集合的所有文档"""
        data = self._load_data()
        return [doc for doc in data if doc['collection_name'] == collection_name]

    def get_collections_summary(self) -> List[Dict]:
        """
        获取所有集合的摘要信息
        Returns:
            按集合分组的摘要列表，每个集合包含：
            - collection_name: 集合名称
            - document_count: 文档数量
            - total_chunks: 总块数
            - documents: 文档列表
        """
        data = self._load_data()
        # 按集合分组
        collections = {}
        for doc in data:
            col_name = doc['collection_name']
            if col_name not in collections:
                collections[col_name] = {
                    "collection_name": col_name,
                    "documents": [],
                    "total_chunks": 0
                }
            collections[col_name]["documents"].append({
                "file_name": doc['file_name'],
                "chunks": doc['chunks'],
                "upload_time": doc['upload_time']
            })
            collections[col_name]["total_chunks"] += doc['chunks']
        # 转换为列表
        result = []
        for col_name, info in collections.items():
            result.append({
                "collection_name": col_name,
                "document_count": len(info["documents"]),
                "total_chunks": info["total_chunks"],
                "documents": info["documents"]
            })
        return result

    def remove_document(self, collection_name: str, file_name: str) -> bool:
        """
        删除某个文档的记录
        Args:
            collection_name: 集合名称
            file_name: 文件名
        Returns:
            是否删除成功
        """
        data = self._load_data()
        original_count = len(data)
        data = [doc for doc in data
                if not (doc['collection_name'] == collection_name
                        and doc['file_name'] == file_name)]
        if len(data) < original_count:
            self._save_data(data)
            logger.info(f"删除文档记录: {file_name} from {collection_name}")
            return True
        return False

    def remove_collection(self, collection_name: str) -> bool:
        """
        删除整个集合的所有记录
        Args:
            collection_name: 集合名称
        Returns:
            是否删除成功
        """
        data = self._load_data()
        original_count = len(data)
        data = [doc for doc in data if doc['collection_name'] != collection_name]
        if len(data) < original_count:
            self._save_data(data)
            logger.info(f"删除集合记录: {collection_name}")
            return True
        return False