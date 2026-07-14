# 金融智学平台 - 前端项目

一个基于 Vue 3 + TypeScript + Tailwind CSS 的金融基础知识科普学习平台。

## 项目特性

- 🎨 **现代化 UI**: 使用 Tailwind CSS 完全还原原型图设计
- 🚀 **Vue 3 + TypeScript**: 类型安全的现代化开发体验
- 📱 **响应式设计**: 支持桌面端和移动端
- 🌙 **深色模式**: 内置深色主题支持
- 🔐 **权限管理**: 用户端和管理端分离
- 💬 **智能问答**: 支持流式和非流式 AI 对话
- 📊 **概念辨析**: 单概念解析和多概念对比
- 📰 **政策新闻**: AI 驱动的新闻分析
- 👤 **个人中心**: 学习记录、清单和收藏管理

## 技术栈

- **框架**: Vue 3.5 + TypeScript
- **构建工具**: Vite 7
- **路由**: Vue Router 5
- **状态管理**: Pinia
- **HTTP 客户端**: Axios
- **样式**: Tailwind CSS 3
- **图标**: Material Symbols

## 项目结构

```
src/
├── api/              # API 接口封装
├── assets/           # 静态资源
├── components/       # 公共组件
├── layouts/          # 布局组件
├── router/           # 路由配置
├── stores/           # 状态管理
├── types/            # TypeScript 类型
├── utils/            # 工具函数
└── views/            # 页面组件
    ├── auth/         # 认证页面
    ├── user/         # 用户端页面
    └── admin/        # 管理端页面
```

## 快速开始

### 环境要求

- Node.js >= 20.19.0 或 >= 22.12.0
- npm >= 10.0.0

### 安装依赖

```bash
npm install
```

### 配置环境变量

创建 `.env` 文件：

```env
VITE_API_BASE_URL=http://localhost:8000
```

### 启动开发服务器

```bash
npm run dev
```

访问 http://localhost:5173

### 构建生产版本

```bash
npm run build
```

### 预览生产版本

```bash
npm run preview
```

## 功能模块

### 用户端

1. **工作台** (`/dashboard`)
   - 全局搜索
   - 快捷入口
   - 学习时间线
   - 学习统计
   - 推荐内容

2. **智能问答** (`/chat`)
   - RAG 模式 / 快速模式切换
   - 流式对话
   - 对话历史
   - 引用面板
   - 知识点提取

3. **概念辨析** (`/concept`)
   - 单概念解析
   - 多概念对比
   - 文本/可视化分析
   - 报告导出

4. **政策新闻** (`/news`)
   - 新闻列表
   - AI 分析面板
   - 概念关联
   - 影响分析

5. **个人中心** (`/profile`)
   - 学习概览
   - 学习记录
   - 学习清单
   - 收藏内容
   - 账户设置

### 管理端

1. **管理仪表盘** (`/admin/dashboard`)
   - 系统统计
   - 快捷操作

2. **知识库管理** (`/admin/knowledge`)
   - 文档上传
   - 文档列表
   - 向量化状态
   - 搜索测试

3. **用户管理** (`/admin/users`)
   - 用户列表
   - 状态管理
   - 数据导出

## 路由说明

### 公开路由
- `/login` - 用户登录
- `/register` - 用户注册

### 用户端路由（需要登录）
- `/dashboard` - 工作台
- `/chat` - 智能问答
- `/concept` - 概念辨析
- `/news` - 政策新闻
- `/profile` - 个人中心

### 管理端路由（需要管理员权限）
- `/admin/dashboard` - 管理仪表盘
- `/admin/knowledge` - 知识库管理
- `/admin/users` - 用户管理

## API 对接

接口文档参见后端 README 或访问 http://localhost:8000/docs

### 主要接口

- 认证接口: `/api/user/auth/*`, `/api/admin/auth/*`
- 聊天接口: `/api/user/chat/*`
- 知识库接口: `/api/admin/knowledge/*`
- 用户管理接口: `/api/admin/users/*`

## 开发规范

### 代码风格

项目使用 ESLint + Prettier 进行代码规范检查：

```bash
npm run lint
```

### 类型检查

```bash
npm run type-check
```

### 组件命名

- 页面组件: `XxxView.vue`
- 布局组件: `XxxLayout.vue`
- 公共组件: `XxxComponent.vue`

## 浏览器支持

- Chrome >= 90
- Firefox >= 88
- Safari >= 14
- Edge >= 90

## 待实现功能

- [ ] 概念关联网络可视化
- [ ] 新闻上传功能（管理端）

## 常见问题

### 1. 启动时报错 "Cannot find module"

确保已正确安装所有依赖：
```bash
npm install
```

### 2. API 请求失败

检查 `.env` 文件中的 `VITE_API_BASE_URL` 配置是否正确。

### 3. 样式不生效

确保 Tailwind CSS 配置正确，重启开发服务器。

## 贡献指南

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 许可证

[MIT License](LICENSE)

## 联系方式

如有问题或建议，请提交 Issue。

---

**版本**: 1.0.0  
**更新日期**: 2026-05-15
