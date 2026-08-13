"""
测试检索器模块
验证完整的 RAG 问答流程
"""

import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.document_loader import DocumentLoader
from core.text_splitter import TextSplitter
from core.vector_store import VectorStore
from core.retriever import Retriever

def prepare_test_data():
    """从真实文件准备测试数据"""
    print("=" * 60)
    print("准备测试数据（从真实文件加载）...")
    print("=" * 60)

    store = VectorStore(collection_name="test_retriever")

    # 清理旧数据
    try:
        store.delete_collection("test_retriever")
    except:
        pass

    # 从真实文件加载文档
    loader = DocumentLoader()
    splitter = TextSplitter(chunk_size=500, chunk_overlap=50)

    test_files = ["test/test.txt", "test/test.md", "test/test.csv"]
    all_docs = []

    for file_path in test_files:
        docs = loader.load_file(file_path)
        print(f"  加载 {os.path.basename(file_path)}: {len(docs)} 个文档")
        split_docs = splitter.split_documents(docs)
        print(f"  切分后: {len(split_docs)} 个块")
        all_docs.extend(split_docs)

    store.add_documents(all_docs)
    print(f"\n✓ 已插入 {len(all_docs)} 条文档块（来自真实文件）\n")

def test_basic_qa():
    """测试基本问答"""
    print("=" * 60)
    print("测试 1: 基本问答")
    print("=" * 60)

    store = VectorStore(collection_name="test_retriever")
    retriever = Retriever(vector_store=store)

    # 基于真实文件内容设计问题
    questions = [
        "RAG 是什么技术？",
        "RAG 的核心组件有哪些？",
        "为什么需要 RAG？",
        "RAG 的工作流程是什么？"
    ]

    for question in questions:
        print(f"\n问题: {question}")
        result = retriever.answer_question(question, k=3)

        print(f"答案: {result['answer'][:200]}...")
        print(f"置信度: {result['confidence']:.2f}")
        print(f"参考资料数量: {len(result['sources'])}")

        if result['sources']:
            print(f"第一个来源: {result['sources'][0]['metadata'].get('file_name', '未知')}")

        print("-" * 60)

def test_unrelated_question():
    """测试不相关的问题"""
    print("\n" + "=" * 60)
    print("测试 2: 不相关的问题")
    print("=" * 60)

    store = VectorStore(collection_name="test_retriever")
    retriever = Retriever(vector_store=store)

    question = "今天广州的天气怎么样？"
    print(f"\n问题: {question}")

    result = retriever.answer_question(question, k=3)

    print(f"答案: {result['answer'][:200]}...")
    print(f"置信度: {result['confidence']:.2f}")
    print(f"是否有上下文: {result['has_context']}")

def test_detailed_sources():
    """测试详细的来源信息"""
    print("\n" + "=" * 60)
    print("测试 3: 查看详细来源信息")
    print("=" * 60)

    store = VectorStore(collection_name="test_retriever")
    retriever = Retriever(vector_store=store)

    question = "RAG 解决了大语言模型的哪些问题？"
    print(f"\n问题: {question}")

    result = retriever.answer_question(question, k=5)

    print(f"\n答案:\n{result['answer']}\n")
    print(f"置信度: {result['confidence']:.2f}")

    print("\n参考资料:")
    for source in result['sources']:
        print(f"\n  [{source['index']}] 距离: {source['distance']:.4f}")
        print(f"      文件: {source['metadata'].get('file_name', '未知')}")
        print(f"      内容: {source['content'][:100]}...")

def test_cross_file_qa():
    """测试跨文件问答（问题涉及多个文件的内容）"""
    print("\n" + "=" * 60)
    print("测试 4: 跨文件问答")
    print("=" * 60)

    store = VectorStore(collection_name="test_retriever")
    retriever = Retriever(vector_store=store)

    # 这些问题在 test.txt 和 test.md 中都有相关内容
    questions = [
        "RAG 的核心组件包括哪些？",
        "文本切分器的作用是什么？"
    ]

    for question in questions:
        print(f"\n问题: {question}")
        result = retriever.answer_question(question, k=5)

        print(f"答案: {result['answer'][:300]}...")
        print(f"置信度: {result['confidence']:.2f}")

        # 显示来源文件
        source_files = set()
        for source in result['sources']:
            file_name = source['metadata'].get('file_name', '未知')
            source_files.add(file_name)
        print(f"涉及文件: {', '.join(source_files)}")

        print("-" * 60)

def cleanup():
    """清理测试数据"""
    print("\n" + "=" * 60)
    print("清理测试数据...")
    print("=" * 60)

    store = VectorStore()
    test_collections = ["test_retriever"]

    for name in test_collections:
        try:
            store.delete_collection(name)
            print(f"✓ 已删除: {name}")
        except Exception as e:
            print(f"✗ 删除失败 {name}: {e}")

if __name__ == "__main__":
    print("\n开始测试检索器模块...\n")

    try:
        prepare_test_data()
        test_basic_qa()
        test_unrelated_question()
        test_detailed_sources()
        test_cross_file_qa()

        print("\n" + "=" * 60)
        print("✓ 所有测试完成！")
        print("=" * 60)

        # input("\n按回车键清理测试数据...")
        # cleanup()

    except Exception as e:
        print(f"\n✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()