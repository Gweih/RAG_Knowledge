import sys
import os
import json
from server import create_app

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def get_test_client():
    """创建 Flask 测试客户端"""
    app = create_app()
    app.config['TESTING'] = True
    client = app.test_client()
    return client

def test_home():
    """测试首页（健康检查）"""
    print("=" * 60)
    print("测试 0: 首页（健康检查）")
    print("=" * 60)
    client = get_test_client()
    response = client.get('/')
    print(f"状态码: {response.status_code}")
    data = json.loads(response.data)
    print(f"服务名: {data.get('service')}")
    print(f"状态: {data.get('status')}")
    print(f"接口列表: {list(data.get('endpoints', {}).keys())}")
    print()

def test_upload():
    """测试上传文档接口"""
    print("=" * 60)
    print("测试 1: 上传文档（POST /api/upload）")
    print("=" * 60)
    client = get_test_client()
    # 测试上传文件
    test_files = [
        "test/test.txt",
        "test/test.md",
        "test/test.csv"
    ]
    for file_path in test_files:
        print(f"\n上传: {file_path}")
        response = client.post('/api/upload', json={
            "file_path": file_path,
            "collection_name": "test_api_collection",
            "chunk_size": 500,
            "chunk_overlap": 50
        })
        data = json.loads(response.data)
        print(f"  状态码: {response.status_code}")
        print(f"  结果: {data.get('message')}")
        print(f"  文件: {data.get('file_name')}")
        print(f"  块数: {data.get('chunks')}")
        print(f"  集合: {data.get('collection')}")

    # 测试上传不存在文件
    print(f"\n上传不存在的文件:")
    response = client.post('/api/upload', json={
        "file_path": "test/not_exist.txt",
        "collection_name": "test_api_collection"
    })
    data = json.loads(response.data)
    print(f"  状态码: {response.status_code}")
    print(f"  结果: {data.get('message')}")
    # 测试缺少参数
    print(f"\n缺少 file_path 参数:")
    response = client.post('/api/upload', json={})
    data = json.loads(response.data)
    print(f"  状态码: {response.status_code}")
    print(f"  结果: {data.get('message')}")
    print()

def test_query():
    """测试提问接口"""
    print("=" * 60)
    print("测试 2: 提问（POST /api/query）")
    print("=" * 60)
    client = get_test_client()
    questions = [
        "RAG 是什么技术？",
        "RAG 解决了哪些问题？",
        "RAG 的核心组件有哪些？"
    ]

    for question in questions:
        print(f"\n问题: {question}")
        response = client.post('/api/query', json={
            "question": question,
            "collection_name": "test_api_collection",
            "k": 3
        })
        data = json.loads(response.data)
        print(f"  状态码: {response.status_code}")
        print(f"  答案: {data.get('answer', '')[:200]}...")
        print(f"  置信度: {data.get('confidence', 0):.2f}")
        print(f"  来源数: {len(data.get('sources', []))}")
        # 显示来源文件名
        for source in data.get('sources', []):
            file_name = source.get('metadata', {}).get('file_name', '未知')
            print(f"    - 来源: {file_name}")

    # 测试缺少参数
    print(f"\n缺少 question 参数:")
    response = client.post('/api/query', json={})
    data = json.loads(response.data)
    print(f"  状态码: {response.status_code}")
    print(f"  结果: {data.get('message')}")
    print()

def test_search():
    """测试相似度搜索接口"""
    print("=" * 60)
    print("测试 3: 相似度搜索（POST /api/search）")
    print("=" * 60)

    client = get_test_client()

    queries = [
        "向量数据库",
        "文本切分器的作用"
    ]

    for query_text in queries:
        print(f"\n查询: {query_text}")

        response = client.post('/api/search', json={
            "query": query_text,
            "collection_name": "test_api_collection",
            "k": 3
        })

        data = json.loads(response.data)
        print(f"  状态码: {response.status_code}")
        print(f"  结果数: {data.get('result_count', 0)}")

        for result in data.get('results', []):
            file_name = result.get('metadata', {}).get('file_name', '未知')
            distance = result.get('distance', 0)
            content = result.get('content', '')[:80]
            print(f"    - [{file_name}] 距离={distance:.4f}: {content}...")

    print()

def test_list_collections():
    """测试列出集合接口"""
    print("=" * 60)
    print("测试 4: 列出集合（GET /api/collections）")
    print("=" * 60)

    client = get_test_client()

    response = client.get('/api/collections')
    data = json.loads(response.data)

    print(f"状态码: {response.status_code}")
    print(f"集合数量: {data.get('count', 0)}")
    print(f"集合列表: {data.get('collections', [])}")
    print()

def test_collection_info():
    """测试获取集合信息接口"""
    print("=" * 60)
    print("测试 5: 获取集合信息（GET /api/collection/<name>/info）")
    print("=" * 60)

    client = get_test_client()

    response = client.get('/api/collection/test_api_collection/info')
    data = json.loads(response.data)

    print(f"状态码: {response.status_code}")
    info = data.get('info', {})
    for key, value in info.items():
        print(f"  {key}: {value}")
    print()

def test_delete_collection():
    """测试删除集合接口"""
    print("=" * 60)
    print("测试 6: 删除集合（DELETE /api/collection/<name>）")
    print("=" * 60)

    client = get_test_client()

    response = client.delete('/api/collection/test_api_collection')
    data = json.loads(response.data)

    print(f"状态码: {response.status_code}")
    print(f"结果: {data.get('message')}")

    # 验证删除后集合列表
    response = client.get('/api/collections')
    data = json.loads(response.data)
    print(f"删除后集合列表: {data.get('collections', [])}")
    print()

if __name__ == "__main__":
    print("\n开始测试 API 接口...\n")

    try:
        test_home()
        test_upload()
        test_query()
        test_search()
        test_list_collections()
        test_collection_info()
        test_delete_collection()

        print("=" * 60)
        print("✓ 所有 API 测试完成！")
        print("=" * 60)

    except Exception as e:
        print(f"\n✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()