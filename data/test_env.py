import os
from dotenv import load_dotenv
from pyexpat import model
from pymilvus import connections
from dashscope import TextEmbedding

load_dotenv()

print("=" * 50)
print("环境验证")
print("=" * 50)

# 测试 Milvus 连接
print("\n[1/3] 测试 Milvus 连接...")
try:
    connections.connect(
        "default",
        host=os.getenv("MILVUS_HOST"),
        port=os.getenv("MILVUS_PORT")
    )
    print("Milvus 连接成功")
except Exception as e:
    print(f"Milvus 连接失败: {e}")
    print("请确保 Milvus 已启动：docker-compose up -d")

# 测试是否填写 API Key
print("\n[2/3] 检查 DashScope API Key...")
api_key = os.getenv("DASHSCOPE_API_KEY")
if api_key and len(api_key) > 10:
    print(f"API Key 已配置 (长度: {len(api_key)})")
else:
    print("API Key 未配置或无效")
    print("请检查 .env 文件中的 DASHSCOPE_API_KEY")

# 测试嵌入模型
print("\n[3/3] 测试嵌入模型...")
try:
    resp = TextEmbedding.call(
        model=os.getenv("EMBEDDING_MODEL"),
        input="测试文本",
        api_key=api_key
    )
    if resp.status_code == 200:
        embedding_dim = len(resp.output['embeddings'][0]['embedding'])
        print(f"嵌入模型可用 (向量维度: {embedding_dim})")
        # print(resp)
    else:
        print(f"嵌入模型调用失败: {resp.message}")
except Exception as e:
    print(f"嵌入模型测试失败: {e}")

print("\n" + "=" * 50)
print("环境验证完成")
print("=" * 50)