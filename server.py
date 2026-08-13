"""
RAG 知识库问答系统 - Flask 服务入口

启动方式：
    python server.py

API 文档：
    POST   /api/upload              上传文档
    POST   /api/query               提问
    POST   /api/search              相似度搜索
    GET    /api/collections         列出所有集合
    GET    /api/collection/<name>/info  获取集合详情
    DELETE /api/collection/<name>   删除集合
"""

import os
import sys
import logging
from pathlib import Path
from dotenv import load_dotenv

# 加载环境变量
env_path = Path(__file__).parent / '.env'
load_dotenv(dotenv_path=env_path)

# 确保项目根目录在 Python 路径中
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, jsonify
from flask_cors import CORS
from api.routes import api_bp

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_app():
    """
    创建 Flask 应用

    使用工厂函数模式（Application Factory）
    好处：可以在不同配置下创建不同的应用实例
    """
    app = Flask(__name__)

    # 启用跨域支持（允许前端从不同域名访问 API）
    CORS(app)

    # 注册 API 蓝图
    app.register_blueprint(api_bp)

    # 首页（健康检查）
    @app.route('/')
    def index():
        return jsonify({
            "service": "RAG 知识库问答系统",
            "status": "运行中",
            "version": "1.0.0",
            "endpoints": {
                "upload": "POST /api/upload",
                "query": "POST /api/query",
                "search": "POST /api/search",
                "collections": "GET /api/collections",
                "collection_info": "GET /api/collection/<name>/info",
                "delete_collection": "DELETE /api/collection/<name>"
            }
        })

    logger.info("Flask 应用创建完成")
    return app

if __name__ == '__main__':
    app = create_app()

    host = os.getenv('FLASK_HOST', '0.0.0.0')
    port = int(os.getenv('FLASK_PORT', 5000))
    debug = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'

    print("=" * 60)
    print("RAG 知识库问答系统 - 启动中...")
    print(f"API 地址: http://{'localhost' if host == '0.0.0.0' else host}:{port}")
    print(f"调试模式: {'开启' if debug else '关闭'}")
    print("=" * 60)

    app.run(host=host, port=port, debug=debug)