# RAG 知识库入门指南

## 什么是 RAG？

RAG（Retrieval-Augmented Generation）是一种将信息检索与大语言模型结合的技术。

### 核心组件

- **向量数据库**：存储文档的向量表示
- **嵌入模型**：将文本转换为向量
- **LLM**：生成最终回答

## 代码示例

```python
from langchain_core.documents import Document

doc = Document(page_content="Hello RAG")
print(doc.page_content)
```

## 为什么需要 RAG？

1. 大语言模型的知识存在截止日期，无法获取最新信息
2. 模型可能产生幻觉，编造不存在的知识
3. 通用模型缺乏特定领域的专业知识

> RAG 就像开卷考试：参考书是知识库，翻书能力是检索系统，大脑是语言模型。

## 总结

RAG 通过检索增强生成，让 AI 的回答更加准确、可靠、可溯源。
