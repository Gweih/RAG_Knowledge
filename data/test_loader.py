"""
文档加载器测试脚本（简化版）
"""

import sys
from pathlib import Path

# 路径设置
SCRIPT_DIR = Path(__file__).parent
PROJECT_ROOT = SCRIPT_DIR.parent
TEST_DIR = SCRIPT_DIR / "test"
sys.path.insert(0, str(PROJECT_ROOT))

from core.document_loader import DocumentLoader

def main():
    loader = DocumentLoader()

    print("=" * 50)
    print("文档加载器测试")
    print("=" * 50)

    # 测试 1: 单独加载每个文件
    print("\n【单独加载】")
    for file_path in sorted(TEST_DIR.glob("*")):
        if file_path.is_file() and loader.is_supported(str(file_path)):
            docs = loader.load_file(str(file_path))
            status = "✓" if docs else "✗"
            print(f"  {status} {file_path.name:15} -> {len(docs)} 个文档")

    # 测试 2: 批量加载整个目录
    print("\n【批量加载目录】")
    docs = loader.load_directory(str(TEST_DIR))
    print(f"  总共加载了 {len(docs)} 个文档")

    print("\n" + "=" * 50)
    print("测试完成")
    print("=" * 50)

if __name__ == "__main__":
    main()