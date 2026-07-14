# 金融知识科普智能问答系统

基于大语言模型与 RAG（检索增强生成）架构的金融智能科普平台。系统以金融科普为核心，构建了包含国家政策、金融术语、金融常识的本地知识库，通过语义分块、混合检索策略实现精准的金融知识问答。

## 技术栈

- **后端**: FastAPI + SQLAlchemy + LangChain
- **前端**: Vue 3 + TypeScript + Pinia + TailwindCSS + ECharts
- **数据库**: MySQL 
- **LLM**: 阿里云百炼 DeepSeek V3.2
- **Embedding**: 阿里云百炼 text-embedding-v4
- **向量存储**: FAISS
- **导出**: OpenPyXL (Excel) + ReportLab (PDF)

## 快速开始

### 1. 后端

```bash
cd backend
pip install -r requirements.txt

# 配置 .env（数据库、API Key 等）
# 初始化数据库
python data/init_db.py
python data/init_achievements.py

# 上传知识文档到向量库
python data/upload_knowledge.py

# 启动服务
python run.py
```

后端运行在 http://localhost:8000，API 文档：http://localhost:8000/docs

### 2. 前端

```bash
cd frontend
npm install
npm run dev
```

前端运行在 http://localhost:5173

## 核心功能

### 智能问答 (QA)
- 基于 RAG 的金融知识问答，自动检索知识库相关文档
- 支持 RAG 模式（完整响应+知识来源）和快速模式（流式 SSE 输出）
- 对话历史记忆，支持多轮对话

### 概念辨析 (Concept)
- **单概念解析**: 文本分析 / 可视化分析（雷达图+特性卡片，可导出 HTML）
- **多概念对比**: 文本对比 / 结构化表格对比（可导出 Excel）
- 自动验证是否为金融概念

### 新闻资讯 (News)
- 通过 akshare 实时获取东方财富/财新财经新闻
- AI 深度分析新闻，生成结构化报告（摘要、市场影响、风险提示等）
- 分析报告自动生成 PDF，支持下载
- 新闻收藏与分享

### 学习中心 (Learning)
- 学习记录自动追踪（问答/概念/新闻）
- 学习清单管理（待学习/进行中/已完成）
- 内容收藏
- 成就系统（学习时长/提问次数/连续天数等解锁条件）
- 学习连续天数统计
- 书籍推荐（前端本地管理）

### 管理后台 (Admin)
- 知识库管理：上传文档（TXT/PDF/DOCX）→ 自动分块 → 向量化存储
- 知识库搜索测试
- 用户管理（启用/禁用）
- 系统统计

### 用户系统
- 注册/登录（JWT 认证）
- 邮箱验证码密码重置（QQ SMTP）
- 管理员/普通用户角色区分


## 项目结构

```
financeAi/
├── backend/                          # 后端 (FastAPI)
│   ├── app/                          # 主应用
│   │   ├── api/                      # API 路由层
│   │   │   ├── auth.py              # 认证：注册/登录/密码重置
│   │   │   ├── auth_service.py      # 认证业务逻辑
│   │   │   ├── chat.py             # 对话：消息发送/流式输出/导出/对话管理
│   │   │   ├── chat_service.py     # 对话业务逻辑（路由到各 Agent）
│   │   │   ├── learning.py         # 学习中心：记录/清单/收藏/统计/成就
│   │   │   ├── news.py             # 新闻：实时获取/搜索/AI分析/收藏/分享
│   │   │   ├── admin.py            # 管理端：知识库/用户/统计
│   │   │   └── dependencies.py     # 依赖注入（JWT 认证）
│   │   ├── core/                     # AI/RAG 核心
│   │   │   ├── llm.py              # LLM 服务（DeepSeek V3.2 via 阿里云百炼）
│   │   │   ├── embeddings.py       # Embedding 服务（text-embedding-v4）
│   │   │   ├── vector_store.py     # FAISS 向量库（分块+检索策略可配置）
│   │   │   ├── memory.py           # 对话记忆（窗口记忆+数据库持久化）
│   │   │   ├── text_chunker.py     # 文本分块（语义段落/滑动窗口）
│   │   │   └── retrieval_strategies.py  # 检索策略（TopK/阈值/重排序）
│   │   ├── models/                   # SQLAlchemy 数据模型
│   │   │   ├── user.py             # 用户
│   │   │   ├── conversation.py     # 对话 + 消息
│   │   │   ├── knowledge.py        # 知识文档
│   │   │   ├── learning.py         # 学习记录/清单/收藏/统计
│   │   │   ├── news.py             # 新闻/分析/收藏/分享
│   │   │   └── achievement.py      # 成就/连续学习
│   │   ├── schemas/                  # Pydantic 请求/响应模型
│   │   ├── services/                 # 业务服务
│   │   │   ├── news_service.py     # 新闻聚合（akshare 实时抓取）
│   │   │   └── reminder_service.py # 学习提醒
│   │   ├── utils/                    # 工具模块
│   │   │   ├── security.py         # 密码哈希 + JWT
│   │   │   ├── data_processor.py   # 文件文本提取（TXT/PDF/DOCX）
│   │   │   ├── export_utils.py     # Excel 导出 + HTML 报告
│   │   │   ├── pdf_generator.py    # PDF 报告生成
│   │   │   ├── report_templates.py # HTML 报告模板
│   │   │   └── email_service.py    # QQ 邮箱 SMTP 验证码
│   │   ├── agents.py                # AI Agent（QA/Concept/Analysis）
│   │   ├── config.py                # 配置管理（从 .env 加载）
│   │   ├── database.py              # 数据库连接
│   │   └── main.py                  # FastAPI 应用入口
│   ├── data/                         # 数据与脚本
│   │   ├── raw/                     # 金融知识文档（28篇）
│   │   ├── vector_db/              # FAISS 持久化索引
│   │   ├── init_db.py              # 数据库初始化
│   │   ├── init_achievements.py    # 成就数据初始化
│   │   └── upload_knowledge.py     # 知识文档批量上传
│   ├── .env                          # 环境变量配置
│   ├── requirements.txt              # Python 依赖
│   └── run.py                        # 启动入口
│
└── frontend/                         # 前端 (Vue 3)
    ├── src/
    │   ├── api/                      # API 调用层
    │   │   ├── auth.ts              # 认证接口
    │   │   ├── chat.ts             # 对话接口（含 SSE 流式）
    │   │   ├── learning.ts         # 学习中心接口
    │   │   ├── news.ts             # 新闻接口
    │   │   └── admin.ts            # 管理端接口
    │   ├── stores/                   # Pinia 状态管理
    │   │   ├── auth.ts             # 认证状态
    │   │   ├── chat.ts             # 对话状态
    │   │   ├── books.ts            # 书籍推荐
    │   │   └── toast.ts            # 全局通知
    │   ├── views/                    # 页面视图
    │   │   ├── auth/               # 登录/注册
    │   │   ├── user/               # 用户端（仪表盘/对话/概念/新闻/个人中心）
    │   │   ├── learning/           # 学习中心（记录/清单/收藏/推荐/成就）
    │   │   └── admin/              # 管理端（仪表盘/知识库/用户）
    │   ├── components/               # 公共组件
    │   ├── layouts/                  # 布局（用户端/管理端）
    │   ├── router/                   # 路由配置
    │   ├── types/                    # TypeScript 类型定义
    │   └── utils/                    # 工具（Axios 封装）
    ├── package.json
    ├── vite.config.ts                # Vite 配置（/api 代理到后端）
    └── tailwind.config.js            # TailwindCSS 配置
```

## 环境变量配置 (.env)

```env
# 数据库
DATABASE_URL=mysql+pymysql://root:password@localhost:3306/finance_qa

# JWT
SECRET_KEY=your-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# LLM（阿里云百炼 DeepSeek V3.2）
LLM_API_KEY=your-dashscope-api-key
LLM_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
LLM_MODEL=deepseek-v3.2

# Embedding（阿里云百炼 text-embedding-v4）
EMBEDDING_API_KEY=your-dashscope-api-key
EMBEDDING_MODEL=text-embedding-v4

# 向量库路径
VECTOR_DB_PATH=./data/vector_db

# SMTP（QQ 邮箱，用于密码重置）
SMTP_SERVER=smtp.qq.com
SMTP_PORT=587
SENDER_EMAIL=your-email@qq.com
SMTP_PASSWORD=your-smtp-authorization-code
SENDER_NAME=金融智学平台
```

## API 端点概览

### 用户端 `/api/user`

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /auth/register | 用户注册 |
| POST | /auth/login | 用户登录 |
| GET | /auth/me | 获取当前用户 |
| POST | /auth/send-reset-code | 发送密码重置验证码 |
| POST | /auth/reset-password | 重置密码 |
| POST | /chat/ | 发送消息（RAG/流式） |
| GET | /chat/conversations | 获取对话列表 |
| DELETE | /chat/conversations/{id} | 删除对话 |
| GET | /news/latest | 获取最新新闻 |
| GET | /news/search | 搜索新闻 |
| POST | /news/analyze | AI 分析新闻 |
| POST | /news/favorite/{id} | 收藏新闻 |
| GET | /learning/records | 学习记录 |
| GET | /learning/list | 学习清单 |
| GET | /learning/favorites | 收藏列表 |
| GET | /learning/stats/dashboard | 学习统计 |
| GET | /learning/achievements/user | 用户成就 |
| GET | /learning/streak | 连续学习天数 |
| POST | /learning/export | 导出数据 |

### 管理端 `/api/admin`

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /auth/login | 管理员登录 |
| POST | /knowledge/upload | 上传知识文档 |
| GET | /knowledge | 知识库列表 |
| DELETE | /knowledge/{id} | 删除文档 |
| GET | /knowledge/search | 搜索测试 |
| GET | /users | 用户列表 |
| GET | /stats | 系统统计 |

## 架构说明

### RAG 流程

```
用户提问 → 文本向量化 → FAISS 相似度检索 → 构建上下文 → LLM 生成回答
```

### 分块策略
- **语义段落分块**（默认）：按自然段落切分，保留语义完整性，超长段落自动滑动窗口二次切分
- **滑动窗口分块**：固定窗口大小滑动，保留跨块上下文

### 检索策略
- **TopK**（默认）：返回最相似的 K 个文档
- **相似度阈值**：只返回超过阈值的结果


### AI Agent

| Agent | 功能 | 输出 |
|-------|------|------|
| QAAgent | 金融知识问答 | 纯文本回答 + 知识来源 |
| ConceptAgent | 概念解析/对比 | 文本 / JSON（图表/表格） |
| AnalysisAgent | 政策/新闻分析 | 结构化分析报告 |
