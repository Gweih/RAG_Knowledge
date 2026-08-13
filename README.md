# RAG_Knowledge

<div align="center">

**基于 LangChain + Milvus + DashScope 的本地 RAG 知识库问答助手**

![首页.png](data/images/%E9%A6%96%E9%A1%B5.png)

[![Python](https://img.shields.io/badge/Python-3.13-blue.svg)](https://www.python.org/) [![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

上传文档 → 切片 → 向量化入库 → 检索增强问答

</div>

## ✨ 功能特性

| 模块 | 说明 |
|------|------|
| 📄 文档解析 | 支持 PDF / Word / Excel / Markdown / TXT / CSV |
| 🔪 文本切片 | 智能分块，保留语义完整性 |
| 🧠 向量存储 | Milvus 向量数据库，支持多集合管理 |
| 🔍 相似度检索 | 基于向量的语义搜索 |
| 🤖 智能问答 | DashScope 大模型 + 检索上下文（RAG） |
| 📋 文档跟踪 | 记录文档处理状态，避免重复入库 |
| 🖥️ Web 界面 | Vue3 前端：问答 / 知识库 / 搜索 / 上传 |

## 🏗️ 技术栈

| 层级 | 技术 |
|------|------|
| 后端框架 | Python · Flask |
| RAG 框架 | LangChain |
| 向量数据库 | Milvus |
| 模型服务 | 阿里云 DashScope（嵌入 + 大模型） |
| 前端 | Vue 3 · Vite |
| 测试 | pytest + 真实文档驱动 |

## 📡 API 一览

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/upload` | 上传文档 |
| POST | `/api/query` | 提问（RAG 问答） |
| POST | `/api/search` | 相似度搜索 |
| GET | `/api/collections` | 列出所有集合 |
| GET | `/api/collection/<name>/info` | 获取集合详情 |
| DELETE | `/api/collection/<name>` | 删除集合 |
| GET | `/` | 健康检查 |

## 📂 目录结构

```
RAG_Knowledge/
├── core/                  # 核心模块：文档加载、切片、向量存储、检索
│   ├── document_loader.py
│   ├── text_splitter.py
│   ├── vector_store.py
│   └── retriever.py
├── api/                   # Flask API 路由
│   └── routes.py
├── utils/                 # 工具模块
│   └── document_tracker.py
├── rag_front/             # Vue3 前端
│   └── src/views/         # 问答 / 知识库 / 搜索 / 上传 四个视图
├── data/
│   ├── test/              # 测试文档与测试脚本
│   └── uploads/           # 本地上传目录
├── server.py              # 后端入口
├── requirements.txt       # Python 依赖
└── .env.example           # 环境变量模板
```

## 🚀 快速开始

### 前置条件

- Python 3.13
- Node.js 26.3.0
- 一个运行中的 Milvus 实例
- 阿里云 DashScope API Key

### 1. 安装后端依赖

```bash
git clone https://github.com/Gweih/RAG_Knowledge.git
cd RAG_Knowledge

pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
cp .env.example .env
```

编辑 `.env` 填入真实配置：

| 变量 | 说明 |
|------|------|
| `MILVUS_HOST` / `MILVUS_PORT` | Milvus 服务地址 |
| `DASHSCOPE_API_KEY` | 阿里云 DashScope 密钥 |
| `EMBEDDING_MODEL` | 嵌入模型名称 |
| `LLM_MODEL` / `LLM_BASE_URL` | 大模型名称与服务地址 |
| `FLASK_HOST` / `FLASK_PORT` / `FLASK_DEBUG` | 后端服务配置 |
| `DEFAULT_COLLECTION` | 默认集合名 |

### 3. 启动后端

```bash
python server.py
```

启动成功后访问 `http://localhost:5000` 可查看服务状态与 API 列表。

### 4. 启动前端

```bash
cd rag_front
npm install
npm run dev
```

按终端提示在浏览器打开前端页面。

## ⚠️ 注意事项

- `DASHSCOPE_API_KEY` 是个人密钥，请勿提交到版本库或分享给他人
- 本项目仅供学习交流使用

## 📄 许可证

[MIT](LICENSE) © 2026 【Gweih】
