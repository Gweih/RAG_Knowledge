"""
测试向量存储模块
验证 Milvus 的写入和搜索功能
"""

import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.document_loader import DocumentLoader
from core.text_splitter import TextSplitter
from core.vector_store import VectorStore

def test_basic_operations():
    """测试基本操作：从真实文件加载、插入数据、搜索"""
    print("=" * 60)
    print("测试 1: 基本操作（从真实文件加载）")
    print("=" * 60)

    # 1. 初始化向量存储（使用测试集合，不影响正式数据）
    store = VectorStore(collection_name="test_collection")

    # 清理旧数据
    try:
        store.delete_collection("test_collection")
    except:
        pass

    # 2. 从真实文件加载文档
    loader = DocumentLoader()
    splitter = TextSplitter(chunk_size=500, chunk_overlap=50)

    # 加载 test.txt
    txt_docs = loader.load_file("test/test.txt")
    print(f"\n加载 test.txt: {len(txt_docs)} 个文档")
    split_txt = splitter.split_documents(txt_docs)
    print(f"切分后: {len(split_txt)} 个块")

    # 加载 test.md
    md_docs = loader.load_file("test/test.md")
    print(f"加载 test.md: {len(md_docs)} 个文档")
    split_md = splitter.split_documents(md_docs)
    print(f"切分后: {len(split_md)} 个块")

    # 加载 test.csv
    csv_docs = loader.load_file("test/test.csv")
    print(f"加载 test.csv: {len(csv_docs)} 个文档")
    split_csv = splitter.split_documents(csv_docs)
    print(f"切分后: {len(split_csv)} 个块")

    # 3. 合并所有文档块并插入
    all_docs = split_txt + split_md + split_csv
    print(f"\n总共 {len(all_docs)} 个文档块，开始插入...")
    store.add_documents(all_docs)

    # 4. 查看集合信息
    print("\n集合信息:")
    info = store.get_collection_info()
    for key, value in info.items():
        print(f"  {key}: {value}")

    # 5. 测试搜索（基于真实文件内容提问）
    print("\n搜索测试:")
    queries = [
        "RAG 是什么技术？",
        "RAG 的核心组件有哪些？",
        "为什么需要 RAG？"
    ]

    for query in queries:
        print(f"\n  查询: {query}")
        results = store.search(query, k=2)
        for i, (doc, score) in enumerate(results):
            print(f"    结果 {i+1} (距离={score:.4f}):")
            print(f"      来源: {doc.metadata.get('file_name', '未知')}")
            print(f"      内容: {doc.page_content[:80]}...")

def test_append_documents():
    """测试追加文档到已有集合"""
    print("\n" + "=" * 60)
    print("测试 2: 追加文档")
    print("=" * 60)

    store = VectorStore(collection_name="test_collection")

    # 查看追加前的数量
    info_before = store.get_collection_info()
    print(f"\n追加前文档数: {info_before.get('document_count', 0)}")

    # 从 test.csv 加载文档并追加（csv 内容和 txt/md 不同，适合测试追加）
    loader = DocumentLoader()
    splitter = TextSplitter(chunk_size=500, chunk_overlap=50)

    csv_docs = loader.load_file("test/test.csv")
    split_csv = splitter.split_documents(csv_docs)

    print(f"准备追加: {len(split_csv)} 个文档块（来自 test.csv）")
    store.add_documents(split_csv)

    # 查看追加后的数量
    info_after = store.get_collection_info()
    print(f"追加后文档数: {info_after.get('document_count', 0)}")

def test_list_collections():
    """测试列出所有集合"""
    print("\n" + "=" * 60)
    print("测试 3: 列出所有集合")
    print("=" * 60)

    store = VectorStore()
    collections = store.list_collections()

    print(f"\nMilvus 中的集合:")
    for name in collections:
        print(f"  - {name}")

def test_with_multiple_files():
    """测试多文件完整流程"""
    print("\n" + "=" * 60)
    print("测试 4: 多文件完整流程（加载 → 切分 → 存储 → 搜索）")
    print("=" * 60)

    # 1. 加载多个文件
    loader = DocumentLoader()
    splitter = TextSplitter(chunk_size=500, chunk_overlap=50)

    test_files = ["test/test.txt", "test/test.md", "test/test.csv"]
    all_split_docs = []

    for file_path in test_files:
        docs = loader.load_file(file_path)
        print(f"\n加载 {file_path}: {len(docs)} 个文档")
        split_docs = splitter.split_documents(docs)
        print(f"切分后: {len(split_docs)} 个块")
        all_split_docs.extend(split_docs)

    print(f"\n总计: {len(all_split_docs)} 个文档块")

    # 2. 存入向量数据库
    store = VectorStore(collection_name="test_multi_files")
    try:
        store.delete_collection("test_multi_files")
    except:
        pass

    store.add_documents(all_split_docs)
    print("存入向量数据库完成")

    # 3. 查看集合信息
    info = store.get_collection_info()
    print(f"集合文档数: {info.get('document_count', 0)}")

    # 4. 搜索测试
    results = store.search("RAG 解决了哪些问题", k=3)
    print(f"\n搜索 'RAG 解决了哪些问题' 的结果:")
    for i, (doc, score) in enumerate(results):
        print(f"  {i+1}. (距离={score:.4f}) [{doc.metadata.get('file_name', '未知')}]")
        print(f"     {doc.page_content[:100]}...")

def cleanup():
    """清理测试集合"""
    print("\n" + "=" * 60)
    print("清理: 删除测试集合")
    print("=" * 60)

    store = VectorStore()
    test_collections = ["test_collection", "test_multi_files"]

    for name in test_collections:
        try:
            store.delete_collection(name)
            print(f"  ✓ 已删除: {name}")
        except Exception as e:
            print(f"  ✗ 删除失败 {name}: {e}")

if __name__ == "__main__":
    print("\n开始测试向量存储模块...\n")

    try:
        test_basic_operations()
        test_append_documents()
        test_list_collections()
        test_with_multiple_files()

        print("\n" + "=" * 60)
        print("✓ 所有测试完成！")
        print("=" * 60)

        # input("\n按回车键清理测试集合...")
        # cleanup()

    except Exception as e:
        print(f"\n✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()