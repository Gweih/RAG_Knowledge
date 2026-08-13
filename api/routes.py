"""
API 路由模块
通过 Flask 蓝图提供 REST API 接口

接口列表：
- POST   /api/upload              上传文档（传文件路径）
- POST   /api/upload_file         上传文档（文件流，兼容前端）
- POST   /api/query               提问
- POST   /api/search              相似度搜索（不调用 LLM）
- GET    /api/collections         列出所有集合
- GET    /api/collections/summary 获取知识库摘要（按集合分组）
- GET    /api/documents           列出所有上传过的文档
- GET    /api/collection/<name>/info  获取集合详情
- POST   /api/collection/<name>/clear 清空集合内容
- DELETE /api/collection/<name>   删除集合
"""

import os
import logging
from pathlib import Path
from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

# 加载环境变量
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

from core.document_loader import DocumentLoader
from core.text_splitter import TextSplitter
from core.vector_store import VectorStore
from core.retriever import Retriever
from utils.document_tracker import DocumentTracker

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 创建蓝图
api_bp = Blueprint('api', __name__, url_prefix='/api')

# 文件上传目录
UPLOAD_FOLDER = os.path.join(Path(__file__).parent.parent, 'data', 'uploads')
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# 初始化文档追踪器
tracker = DocumentTracker()

# ============================================================
# POST /api/upload
# 上传文档：传文件路径
# ============================================================
@api_bp.route('/upload', methods=['POST'])
def upload_document():
    """
    上传文档到知识库（传文件路径）

    请求体（JSON）：
    {
        "file_path": "C:\\Users\\wwh19\\Desktop\\文档.md",
        "collection_name": "my_knowledge_base",
        "chunk_size": 500,
        "chunk_overlap": 50
    }
    """
    try:
        data = request.get_json()

        if not data or 'file_path' not in data:
            return jsonify({
                "success": False,
                "message": "请提供 file_path 参数"
            }), 400

        file_path = data['file_path']
        collection_name = data.get('collection_name', os.getenv('DEFAULT_COLLECTION', 'my_knowledge_base'))
        chunk_size = data.get('chunk_size', 500)
        chunk_overlap = data.get('chunk_overlap', 50)

        if not os.path.exists(file_path):
            return jsonify({
                "success": False,
                "message": f"文件不存在: {file_path}"
            }), 400

        # 1. 加载文档
        loader = DocumentLoader()
        docs = loader.load_file(file_path)
        if not docs:
            return jsonify({
                "success": False,
                "message": "文档加载失败，文件可能为空或格式不支持"
            }), 400

        # 2. 切分文档
        splitter = TextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
        split_docs = splitter.split_documents(docs)
        if not split_docs:
            return jsonify({
                "success": False,
                "message": "文档切分失败"
            }), 500

        # 3. 存入向量数据库
        store = VectorStore(collection_name=collection_name)
        store.add_documents(split_docs)

        # 4. 记录文档上传信息
        tracker.track_upload(
            collection_name=collection_name,
            file_name=Path(file_path).name,
            file_path=file_path,
            chunks=len(split_docs)
        )

        logger.info(f"文档上传成功: {file_path} -> 集合 '{collection_name}', {len(split_docs)} 个块")

        return jsonify({
            "success": True,
            "message": "文档上传成功",
            "file_name": Path(file_path).name,
            "chunks": len(split_docs),
            "collection": collection_name
        })

    except Exception as e:
        logger.error(f"上传文档失败: {e}")
        return jsonify({
            "success": False,
            "message": f"上传失败: {str(e)}"
        }), 500

# ============================================================
# POST /api/upload_file
# 上传文档：文件流（兼容前端拖拽上传）
# ============================================================
@api_bp.route('/upload_file', methods=['POST'])
def upload_file():
    """
    上传文档到知识库（文件流，兼容前端）

    请求体（FormData）：
    - file: 文件
    - collection_name: 集合名称（可选）
    - chunk_size: 切分块大小（可选，默认 500）
    - chunk_overlap: 切分重叠大小（可选，默认 50）
    """
    try:
        # 检查是否有文件
        if 'file' not in request.files:
            return jsonify({
                "success": False,
                "message": "未找到文件"
            }), 400

        file = request.files['file']

        if file.filename == '':
            return jsonify({
                "success": False,
                "message": "未选择文件"
            }), 400

        # 获取参数
        collection_name = request.form.get('collection_name', os.getenv('DEFAULT_COLLECTION', 'my_knowledge_base'))
        chunk_size = int(request.form.get('chunk_size', 500))
        chunk_overlap = int(request.form.get('chunk_overlap', 50))

        # 保存文件到临时目录
        # 注意：secure_filename 会去掉中文字符，所以直接用原始文件名
        filename = file.filename
        file_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(file_path)

        logger.info(f"文件已保存到: {file_path}")

        # 1. 加载文档
        loader = DocumentLoader()
        docs = loader.load_file(file_path)
        if not docs:
            return jsonify({
                "success": False,
                "message": "文档加载失败，文件可能为空或格式不支持"
            }), 400

        # 2. 切分文档
        splitter = TextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
        split_docs = splitter.split_documents(docs)
        if not split_docs:
            return jsonify({
                "success": False,
                "message": "文档切分失败"
            }), 500

        # 3. 存入向量数据库
        store = VectorStore(collection_name=collection_name)
        store.add_documents(split_docs)

        # 4. 记录文档上传信息
        tracker.track_upload(
            collection_name=collection_name,
            file_name=filename,
            file_path=file_path,
            chunks=len(split_docs)
        )

        logger.info(f"文件上传成功: {filename} -> 集合 '{collection_name}', {len(split_docs)} 个块")

        return jsonify({
            "success": True,
            "message": "文件上传成功",
            "file_name": filename,
            "chunks": len(split_docs),
            "collection": collection_name
        })

    except Exception as e:
        logger.error(f"文件上传失败: {e}")
        return jsonify({
            "success": False,
            "message": f"上传失败: {str(e)}"
        }), 500

# ============================================================
# POST /api/query
# 提问：检索相关文档 + 调用 LLM 生成答案
# ============================================================
@api_bp.route('/query', methods=['POST'])
def query():
    """
    提问接口（RAG 核心功能）

    请求体（JSON）：
    {
        "question": "什么是 RAG？",
        "collection_name": "my_knowledge_base",
        "k": 5
    }
    """
    try:
        data = request.get_json()

        if not data or 'question' not in data:
            return jsonify({
                "success": False,
                "message": "请提供 question 参数"
            }), 400

        question = data['question']
        collection_name = data.get('collection_name', os.getenv('DEFAULT_COLLECTION', 'my_knowledge_base'))
        k = data.get('k', 5)

        # 1. 初始化向量存储和检索器
        store = VectorStore(collection_name=collection_name)
        retriever = Retriever(vector_store=store)

        # 2. 回答问题
        result = retriever.answer_question(question, k=k)

        logger.info(f"查询完成: '{question}', 置信度: {result['confidence']:.2f}")

        return jsonify({
            "success": True,
            "question": question,
            "answer": result['answer'],
            "confidence": result['confidence'],
            "has_context": result['has_context'],
            "sources": result['sources']
        })

    except Exception as e:
        logger.error(f"查询失败: {e}")
        return jsonify({
            "success": False,
            "message": f"查询失败: {str(e)}"
        }), 500

# ============================================================
# POST /api/search
# 只做相似度搜索，不调用 LLM
# ============================================================
@api_bp.route('/search', methods=['POST'])
def search():
    """
    相似度搜索接口（只检索，不调用 LLM）

    请求体（JSON）：
    {
        "query": "向量数据库",
        "collection_name": "my_knowledge_base",
        "k": 5
    }
    """
    try:
        data = request.get_json()

        if not data or 'query' not in data:
            return jsonify({
                "success": False,
                "message": "请提供 query 参数"
            }), 400

        query_text = data['query']
        collection_name = data.get('collection_name', os.getenv('DEFAULT_COLLECTION', 'my_knowledge_base'))
        k = data.get('k', 5)

        # 搜索
        store = VectorStore(collection_name=collection_name)
        results = store.search(query_text, k=k)

        # 格式化结果
        formatted_results = []
        for doc, distance in results:
            formatted_results.append({
                "content": doc.page_content,
                "distance": distance,
                "metadata": doc.metadata
            })

        return jsonify({
            "success": True,
            "query": query_text,
            "result_count": len(formatted_results),
            "results": formatted_results
        })

    except Exception as e:
        logger.error(f"搜索失败: {e}")
        return jsonify({
            "success": False,
            "message": f"搜索失败: {str(e)}"
        }), 500

# ============================================================
# GET /api/collections
# 列出 Milvus 中所有集合
# ============================================================
@api_bp.route('/collections', methods=['GET'])
def list_collections():
    """列出所有集合"""
    try:
        store = VectorStore()
        collections = store.list_collections()

        return jsonify({
            "success": True,
            "collections": collections,
            "count": len(collections)
        })

    except Exception as e:
        logger.error(f"列出集合失败: {e}")
        return jsonify({
            "success": False,
            "message": f"获取集合列表失败: {str(e)}"
        }), 500

# ============================================================
# GET /api/collections/summary
# 获取知识库摘要（按集合分组，包含文档列表）
# ============================================================
@api_bp.route('/collections/summary', methods=['GET'])
def collections_summary():
    """
    获取知识库摘要信息

    返回按集合分组的文档列表，包含：
    - 集合名称
    - 文档数量
    - 总块数
    - 每个文档的文件名、块数、上传时间
    """
    try:
        summary = tracker.get_collections_summary()

        return jsonify({
            "success": True,
            "collections": summary,
            "count": len(summary)
        })

    except Exception as e:
        logger.error(f"获取知识库摘要失败: {e}")
        return jsonify({
            "success": False,
            "message": f"获取知识库摘要失败: {str(e)}"
        }), 500

# ============================================================
# GET /api/documents
# 列出所有上传过的文档
# ============================================================
@api_bp.route('/documents', methods=['GET'])
def list_documents():
    """列出所有上传过的文档"""
    try:
        documents = tracker.get_all_documents()

        return jsonify({
            "success": True,
            "documents": documents,
            "count": len(documents)
        })

    except Exception as e:
        logger.error(f"获取文档列表失败: {e}")
        return jsonify({
            "success": False,
            "message": f"获取文档列表失败: {str(e)}"
        }), 500

# ============================================================
# GET /api/collection/<name>/info
# 获取集合详细信息
# ============================================================
@api_bp.route('/collection/<name>/info', methods=['GET'])
def collection_info(name):
    """获取集合详细信息"""
    try:
        store = VectorStore()
        info = store.get_collection_info(collection_name=name)

        return jsonify({
            "success": True,
            "info": info
        })

    except Exception as e:
        logger.error(f"获取集合信息失败: {e}")
        return jsonify({
            "success": False,
            "message": f"获取集合信息失败: {str(e)}"
        }), 500

# ============================================================
# POST /api/collection/<name>/clear
# 清空集合内容（保留集合结构，只删除数据）
# ============================================================
@api_bp.route('/collection/<name>/clear', methods=['POST'])
def clear_collection(name):
    """
    清空集合内容

    和删除集合的区别：
    - 清空：数据没了，但集合结构还在，可以继续上传新文档
    - 删除：集合和数据全没了
    """
    try:
        store = VectorStore()
        store.clear_collection(collection_name=name)

        # 同时删除追踪记录
        tracker.remove_collection(name)

        return jsonify({
            "success": True,
            "message": f"集合 '{name}' 已清空"
        })

    except Exception as e:
        logger.error(f"清空集合失败: {e}")
        return jsonify({
            "success": False,
            "message": f"清空集合失败: {str(e)}"
        }), 500

# ============================================================
# DELETE /api/collection/<name>
# 删除集合（完全删除）
# ============================================================
@api_bp.route('/collection/<name>', methods=['DELETE'])
def delete_collection(name):
    """删除集合（完全删除，集合结构也没了）"""
    try:
        store = VectorStore()
        store.delete_collection(collection_name=name)

        # 同时删除追踪记录
        tracker.remove_collection(name)

        return jsonify({
            "success": True,
            "message": f"集合 '{name}' 已删除"
        })

    except Exception as e:
        logger.error(f"删除集合失败: {e}")
        return jsonify({
            "success": False,
            "message": f"删除集合失败: {str(e)}"
        }), 500

# ============================================================
# 错误处理
# ============================================================
@api_bp.errorhandler(404)
def not_found(error):
    return jsonify({
        "success": False,
        "message": "接口不存在"
    }), 404

@api_bp.errorhandler(500)
def internal_error(error):
    return jsonify({
        "success": False,
        "message": "服务器内部错误"
    }), 500