"""
测试文本切分器
验证切分功能是否正常工作
"""

import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.document_loader import DocumentLoader
from core.text_splitter import TextSplitter

def test_split_documents():
    """测试文档切分"""
    print("=" * 60)
    print("测试 1: 切分文档对象")
    print("=" * 60)

    # 1. 加载文档
    loader = DocumentLoader()
    docs = loader.load_file("test/test.txt")
    print(f"\n原始文档数: {len(docs)}")
    print(f"第一个文档长度: {len(docs[0].page_content)} 字符")

    # 2. 切分文档
    splitter = TextSplitter(chunk_size=500, chunk_overlap=50)
    split_docs = splitter.split_documents(docs)
    print(f"\n切分后文档数: {len(split_docs)}")

    # 3. 查看切分结果
    print("\n切分结果:")
    for i, doc in enumerate(split_docs[:5]):  # 只显示前 5 个
        print(f"\n  块 {i+1}:")
        print(f"    长度: {len(doc.page_content)} 字符")
        print(f"    内容预览: {doc.page_content}...")
        print(f"    元数据: {doc.metadata}")

    if len(split_docs) > 5:
        print(f"\n  ... 还有 {len(split_docs) - 5} 个块")

def test_split_text():
    """测试纯文本切分（从真实文件读取）"""
    print("\n" + "=" * 60)
    print("测试 2: 切分纯文本（从 test.md 读取）")
    print("=" * 60)

    # 从真实的 test.md 文件读取文本
    loader = DocumentLoader()
    docs = loader.load_file("test/test.md")

    if not docs:
        print("✗ 无法加载 test.md")
        return

    # 把所有文档块的内容拼接成一段纯文本
    full_text = "\n\n".join(doc.page_content for doc in docs)
    print(f"\n从 test.md 读取的文本长度: {len(full_text)} 字符")

    # 切分文本
    splitter = TextSplitter(chunk_size=200, chunk_overlap=30)
    split_texts = splitter.split_text(full_text)
    print(f"切分后块数: {len(split_texts)}")

    # 查看结果
    print("\n切分结果:")
    for i, text in enumerate(split_texts):
        print(f"\n  块 {i+1}:")
        print(f"    长度: {len(text)} 字符")
        print(f"    内容: {text}")

def test_different_params():
    """测试不同参数"""
    print("\n" + "=" * 60)
    print("测试 3: 不同参数的影响")
    print("=" * 60)

    loader = DocumentLoader()
    docs = loader.load_file("test/test.txt")

    # 测试不同 chunk_size
    params = [
        (200, 20),
        (500, 50),
        (1000, 100)
    ]

    print("\n不同参数的切分结果:")
    for chunk_size, overlap in params:
        splitter = TextSplitter(chunk_size=chunk_size, chunk_overlap=overlap)
        split_docs = splitter.split_documents(docs)
        print(f"\n  chunk_size={chunk_size}, overlap={overlap}:")
        print(f"    切分成 {len(split_docs)} 个块")
        if split_docs:
            avg_len = sum(len(doc.page_content) for doc in split_docs) / len(split_docs)
            print(f"    平均块长度: {avg_len:.0f} 字符")

if __name__ == "__main__":
    print("\n开始测试文本切分器...\n")

    try:
        test_split_documents()
        test_split_text()
        test_different_params()

        print("\n" + "=" * 60)
        print("✓ 所有测试完成！")
        print("=" * 60)

    except Exception as e:
        print(f"\n✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()