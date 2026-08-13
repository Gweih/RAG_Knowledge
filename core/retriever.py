"""
检索器模块
"""

import os
import logging
from typing import List, Dict, Any, Tuple
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI
from langchain_core.documents import Document
from core.vector_store import VectorStore

# 加载环境变量
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Retriever:
    """
    RAG 检索器
    """
    def __init__(self, vector_store: VectorStore = None, collection_name: str = None):
        """
        初始化检索器
        Args:
            vector_store: 向量存储实例，如果不提供则自动创建
            collection_name: 集合名称
        """
        # 初始化向量存储
        if vector_store is None:
            self.vector_store = VectorStore(collection_name=collection_name)
        else:
            self.vector_store = vector_store
        # 初始化 LLM 客户端（使用 OpenAI 兼容接口）
        self.llm_client = OpenAI(
            api_key=os.getenv("DASHSCOPE_API_KEY"),
            base_url=os.getenv("LLM_BASE_URL", "https://ws-vcgl9qzsm30ehpdo.cn-beijing.maas.aliyuncs.com/compatible-mode/v1")
        )
        self.llm_model = os.getenv("LLM_MODEL", "qwen3.7-plus")
        logger.info(f"Retriever 初始化完成，使用模型: {self.llm_model}")

    def answer_question(self, question: str, k: int = 5) -> Dict[str, Any]:
        """
        主流程：回答问题
        Args:
            question: 用户问题
            k: 检索的文档数量，默认 5
        Returns:
            包含答案、来源、置信度的字典
        """
        try:
            logger.info(f"收到问题: {question}")
            # 检索相关文档
            relevant_docs = self.vector_store.search(question, k=k)
            if not relevant_docs:
                logger.warning("未检索到相关文档，将使用 LLM 的通用知识回答")
                answer = self._call_llm(question, "")
                return {
                    "answer": answer,
                    "confidence": 0.0,
                    "sources": [],
                    "has_context": False
                }
            # 组装上下文
            context = self._build_context(relevant_docs)
            # 调用 LLM 生成答案
            answer = self._call_llm(question, context)
            # 计算置信度
            confidence = self._calculate_confidence(relevant_docs)
            # 提取来源信息
            sources = self._extract_sources(relevant_docs)
            result = {
                "answer": answer,
                "confidence": confidence,
                "sources": sources,
                "has_context": True
            }
            logger.info(f"生成答案完成，置信度: {confidence:.2f}")
            return result
        except Exception as e:
            logger.error(f"回答问题失败: {e}")
            return {
                "answer": f"抱歉，处理问题时出错: {str(e)}",
                "confidence": 0.0,
                "sources": [],
                "has_context": False,
                "error": str(e)
            }

    def _build_context(self, docs: List[Tuple[Document, float]]) -> str:
        """
        组装上下文
        Args:
            docs: (Document, 距离分数) 的列表
        Returns:
            拼接后的上下文字符串
        """
        context_parts = []
        for i, (doc, score) in enumerate(docs):
            # 添加参考资料编号和内容
            context_parts.append(f"【参考资料 {i+1}】\n{doc.page_content}")
            # 如果有元数据，也加上
            if doc.metadata:
                source = doc.metadata.get('source', '未知')
                file_name = doc.metadata.get('file_name', '')
                if file_name:
                    context_parts.append(f"来源: {file_name}")
                elif source:
                    context_parts.append(f"来源: {source}")
            context_parts.append("")  # 空行分隔
        context = "\n".join(context_parts)
        logger.info(f"组装上下文完成，共 {len(docs)} 个参考资料")
        return context

    def _call_llm(self, question: str, context: str) -> str:
        """
        调用 LLM 生成答案
        Args:
            question: 用户问题
            context: 参考资料上下文
        Returns:
            LLM 生成的答案
        """
        # 系统提示词
        system_prompt = """
        你是一个智能助手。请基于提供的【参考资料】回答用户的问题。
        要求：
        1. 优先使用参考资料中的信息回答
        2. 如果参考资料不足或与问题无关，可以利用你的通用知识，但要明确说明
        3. 回答要准确、清晰、有条理
        4. 如果参考资料中有相关信息，请在回答中引用
        """

        # 用户提示词
        if context:
            user_prompt = f"""
            用户问题：{question}
            【参考资料】：
            {context}
            请基于以上参考资料回答问题：
            """
        else:
            user_prompt = f"""
            用户问题：{question}
            （未找到相关参考资料，请基于你的通用知识回答）
            """
        try:
            response = self.llm_client.chat.completions.create(
                model=self.llm_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
            )
            answer = response.choices[0].message.content
            logger.info(f"LLM 生成答案完成，长度: {len(answer)} 字符")
            return answer
        except Exception as e:
            logger.error(f"调用 LLM 失败: {e}")
            raise
    def _calculate_confidence(self, docs: List[Tuple[Document, float]]) -> float:
        """
        计算答案的置信度
        Args:
            docs: (Document, 距离分数) 的列表
        Returns:
            置信度分数（0-1，越高越好）
        """
        if not docs:
            return 0.0
        # 提取距离分数
        distances = [score for _, score in docs]
        # Milvus 的距离越小越相似,转换成相似度
        similarities = [1.0 / (1.0 + d) for d in distances]
        max_similarity = max(similarities)
        avg_similarity = sum(similarities) / len(similarities)
        # 综合置信度：最大相似度权重 60%，平均相似度权重 40%
        confidence = max_similarity * 0.6 + avg_similarity * 0.4
        # 限制在 0-1 范围
        confidence = min(confidence, 1.0)
        logger.info(f"计算置信度: {confidence:.2f} (最大相似度: {max_similarity:.2f}, 平均: {avg_similarity:.2f})")
        return confidence

    def _extract_sources(self, docs: List[Tuple[Document, float]]) -> List[Dict[str, Any]]:
        """
        提取来源信息
        Args:
            docs: (Document, 距离分数) 的列表
        Returns:
            来源信息列表
        """
        sources = []
        for i, (doc, score) in enumerate(docs):
            source_info = {
                "index": i + 1,
                "content": doc.page_content,
                "distance": score,
                "metadata": doc.metadata
            }
            sources.append(source_info)
        return sources