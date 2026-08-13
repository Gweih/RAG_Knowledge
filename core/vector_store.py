"""
向量存储模块
负责管理 Milvus 向量数据库的读写操作
"""
import os
import logging
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
from dotenv import load_dotenv
from langchain_core.documents import Document
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_milvus import Milvus
from pymilvus import connections, utility, Collection

# 加载环境变量
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VectorStore:
    """
    向量存储管理器
    封装 Milvus 的所有操作
    """
    def __init__(self, collection_name: str = None):
        """
        初始化向量存储管理器
        Args:
            collection_name: Milvus 集合名称，默认从环境变量读取
        """
        # 从环境变量读取配置
        self.milvus_host = os.getenv("MILVUS_HOST", "localhost")
        self.milvus_port = os.getenv("MILVUS_PORT", "19530")
        self.collection_name = collection_name or os.getenv("DEFAULT_COLLECTION", "my_knowledge_base")
        # 连接 Milvus
        self._connect_milvus()
        # 初始化嵌入模型
        self._init_embeddings()
        # 向量数据库实例
        self.vectorstore = None
        logger.info(f"VectorStore 初始化完成，集合名称: {self.collection_name}")

    def _connect_milvus(self): # 类内部调用
        """
        连接到 Milvus 服务
        """
        try:
            connections.connect(
                "default",
                host=self.milvus_host,
                port=self.milvus_port
            )
            logger.info(f"成功连接 Milvus: {self.milvus_host}:{self.milvus_port}")
        except Exception as e:
            logger.error(f"连接 Milvus 失败: {e}")
            raise

    def _init_embeddings(self):
        """
        初始化嵌入模型
        """
        try:
            api_key = os.getenv("DASHSCOPE_API_KEY")
            if not api_key:
                raise ValueError("未配置 DASHSCOPE_API_KEY 环境变量")
            self.embeddings = DashScopeEmbeddings(
                model=os.getenv("EMBEDDING_MODEL", "text-embedding-v4"),
                dashscope_api_key=api_key
            )
            # 验证嵌入模型是否可用
            test_vector = self.embeddings.embed_query("测试")
            logger.info(f"嵌入模型初始化成功，向量维度: {len(test_vector)}")
        except Exception as e:
            logger.error(f"嵌入模型初始化失败: {e}")
            raise

    def add_documents(self, documents: List[Document], collection_name: str = None):
        """
        添加文档到向量数据库
        Args:
            documents: 切分后的 Document 列表
            collection_name: 可选，指定集合名称（覆盖默认的）
        """
        if not documents:
            logger.warning("没有文档需要添加")
            return
        # 获取实例名
        target_collection = collection_name or self.collection_name
        try:
            # 检查集合是否已经存在
            collection_exists = utility.has_collection(target_collection)
            if collection_exists:
                # ---- 集合已存在：加载并追加 ----
                logger.info(f"集合 '{target_collection}' 已存在，加载并追加数据")
                self.vectorstore = Milvus(
                    embedding_function=self.embeddings,
                    collection_name=target_collection,
                    connection_args={
                        "host": self.milvus_host,
                        "port": self.milvus_port
                    }
                )
                self.collection_name = target_collection
                # 追加文档
                self.vectorstore.add_documents(documents) # 将向量和元数据一起插入到 Milvus 集合
                logger.info(f"成功追加 {len(documents)} 条文档到集合 '{target_collection}'")

            else:
                # ---- 集合不存在：创建并插入 ----
                logger.info(f"集合 '{target_collection}' 不存在，创建新集合并插入数据")
                self.vectorstore = Milvus.from_documents(
                    documents=documents,
                    embedding=self.embeddings,
                    collection_name=target_collection,
                    connection_args={
                        "host": self.milvus_host,
                        "port": self.milvus_port
                    },
                    drop_old=False  # 不删除旧数据
                )
                self.collection_name = target_collection
                logger.info(f"成功创建集合 '{target_collection}' 并插入 {len(documents)} 条文档")
        except Exception as e:
            # 处理 Schema 不兼容的情况
            error_msg = str(e)
            if "non-exist field" in error_msg or "inconsistent" in error_msg:
                logger.warning(f"Schema 不兼容: {e}")
                logger.info("尝试删除旧集合并重建...")
                try:
                    # 删除旧集合
                    if utility.has_collection(target_collection):
                        utility.drop_collection(target_collection)
                    # 重新创建
                    self.vectorstore = Milvus.from_documents(
                        documents=documents,
                        embedding=self.embeddings,
                        collection_name=target_collection,
                        connection_args={
                            "host": self.milvus_host,
                            "port": self.milvus_port
                        },
                        drop_old=True
                    )
                    self.collection_name = target_collection
                    logger.info(f"集合 '{target_collection}' 已重建并写入数据")
                except Exception as rebuild_error:
                    logger.error(f"重建集合失败: {rebuild_error}")
                    raise rebuild_error
            else:
                logger.error(f"添加文档失败: {e}")
                raise

    def search(self, query: str, k: int = 5, collection_name: str = None) -> List[Tuple[Document, float]]:
        """
        相似度搜索
        Args:
            query: 查询文本
            k: 返回结果数量，默认 5
            collection_name: 可选，指定搜索的集合
        Returns:
            (Document, 相似度分数) 的列表
            分数越小越相似（Milvus 用的是距离，不是相似度）
        """
        target_collection = collection_name or self.collection_name
        # 确保 vectorstore 已加载
        if self.vectorstore is None or self.collection_name != target_collection:
            try:
                if utility.has_collection(target_collection):
                    self.vectorstore = Milvus(
                        embedding_function=self.embeddings,
                        collection_name=target_collection,
                        connection_args={
                            "host": self.milvus_host,
                            "port": self.milvus_port
                        }
                    )
                    self.collection_name = target_collection
                    logger.info(f"加载集合用于搜索: {target_collection}")
                else:
                    logger.warning(f"集合 '{target_collection}' 不存在，无法搜索")
                    return []
            except Exception as e:
                logger.error(f"加载集合失败: {e}")
                return []
        try:
            # similarity_search_with_score 返回 (Document, distance) 元组
            results = self.vectorstore.similarity_search_with_score(query=query, k=k)
            logger.info(f"搜索 '{query}'，返回 {len(results)} 个结果")
            return results
        except Exception as e:
            logger.error(f"搜索失败: {e}")
            return []

    def get_collection_info(self, collection_name: str = None) -> Dict[str, Any]:
        """
        获取集合信息
        Returns:
            包含集合名称、文档数量等信息的字典
        """
        target_collection = collection_name or self.collection_name
        info = {
            "collection_name": target_collection,
            "milvus_host": self.milvus_host,
            "milvus_port": self.milvus_port,
        }
        try:
            if utility.has_collection(target_collection):
                # 获取 Collection 对象来读取统计信息
                col = Collection(target_collection)
                col.flush()  # 刷新，确保能看到最新插入的数据
                info["document_count"] = col.num_entities
                info["exists"] = True
            else:
                info["document_count"] = 0
                info["exists"] = False
        except Exception as e:
            logger.error(f"获取集合信息失败: {e}")
            info["error"] = str(e)
        return info

    def list_collections(self) -> List[str]:
        """
        列出 Milvus 中所有的集合
        Returns:
            集合名称列表
        """
        try:
            collections = utility.list_collections()
            logger.info(f"Milvus 中共有 {len(collections)} 个集合")
            return collections
        except Exception as e:
            logger.error(f"列出集合失败: {e}")
            return []

    def delete_collection(self, collection_name: str = None):
        """
        删除集合（完全删除，集合和数据都没了）
        Args:
            collection_name: 要删除的集合名称，默认删除当前集合
        """
        target_collection = collection_name or self.collection_name
        try:
            if utility.has_collection(target_collection):
                utility.drop_collection(target_collection)
                logger.info(f"集合 '{target_collection}' 已删除")
                # 如果删除的是当前集合，重置 vectorstore
                if target_collection == self.collection_name:
                    self.vectorstore = None
            else:
                logger.warning(f"集合 '{target_collection}' 不存在")
        except Exception as e:
            logger.error(f"删除集合失败: {e}")
            raise

    def clear_collection(self, collection_name: str = None):
        """
        清空集合内容（保留集合结构，只删除数据）
        和 delete_collection 的区别：
        - delete_collection: 删除整个集合（集合结构 + 数据全没了）
        - clear_collection: 只清空数据，集合结构还在，可以继续往里写
        Args:
            collection_name: 要清空的集合名称，默认清空当前集合
        """
        target_collection = collection_name or self.collection_name
        try:
            if utility.has_collection(target_collection):
                col = Collection(target_collection)
                # 删除所有数据（pk >= 0 匹配所有记录）
                col.delete(expr="pk >= 0")
                logger.info(f"集合 '{target_collection}' 内容已清空")
                # 重置 vectorstore，下次操作会重新加载
                if target_collection == self.collection_name:
                    self.vectorstore = None
            else:
                logger.warning(f"集合 '{target_collection}' 不存在")
        except Exception as e:
            logger.error(f"清空集合失败: {e}")
            raise