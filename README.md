# 智慧水利应用系统

基于大语言模型的多轮智能水利方案生成系统

## 项目简介

本系统采用 RAG（检索增强生成）+ 大语言模型技术，实现智能水利方案设计、规范解读和工程咨询。支持多轮对话交互、知识库管理、方案生成与优化等功能。

## 技术栈

### 后端
- **框架**: FastAPI
- **数据库**: MySQL 8.0
- **ORM**: SQLAlchemy
- **认证**: JWT
- **AI框架**: LangChain
- **向量库**: FAISS
- **嵌入模型**: sentence-transformers

### 前端
- **框架**: Vue 3 + Vite
- **UI库**: Element Plus
- **状态管理**: Pinia
- **路由**: Vue Router
- **HTTP客户端**: Axios

## 项目结构

```
smart-water-system/
├── backend/                 # 后端代码
│   ├── app/
│   │   ├── api/            # API路由
│   │   │   ├── routes/     # 路由模块
│   │   │   └── deps.py     # 依赖注入
│   │   ├── core/           # 核心配置
│   │   │   ├── config.py   # 配置文件
│   │   │   └── security.py # 安全模块
│   │   ├── db/             # 数据库
│   │   │   └── database.py
│   │   ├── models/         # 数据模型
│   │   │   └── models.py
│   │   ├── schemas/        # Pydantic模型
│   │   │   └── schemas.py
│   │   └── services/       # 业务服务
│   │       └── ai_service.py
│   ├── main.py             # 应用入口
│   ├── requirements.txt    # Python依赖
│   └── .env.example        # 环境变量示例
├── frontend/               # 前端代码
│   ├── src/
│   │   ├── api/           # API封装
│   │   ├── layouts/       # 布局组件
│   │   ├── router/        # 路由配置
│   │   ├── stores/        # 状态管理
│   │   ├── styles/        # 全局样式
│   │   ├── views/         # 页面组件
│   │   ├── App.vue
│   │   └── main.js
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
└── database/              # 数据库脚本
    └── init.sql           # 初始化SQL
```

## 快速开始

### 1. 数据库初始化

```bash
# 登录MySQL
mysql -u root -p

# 执行初始化脚本
source database/init.sql
```

### 2. 后端启动

```bash
cd backend

# 安装依赖
pip install -r requirements.txt

# 复制环境变量文件并修改配置
cp .env.example .env
# 编辑 .env 文件，配置数据库连接等信息

# 启动服务
python main.py
```

后端服务将在 http://localhost:8000 启动

API文档: http://localhost:8000/docs

### 3. 前端启动

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端服务将在 http://localhost:3000 启动

## 默认账号

- **管理员账号**: admin
- **密码**: admin123

## 核心功能

### 1. 用户认证
- 用户注册/登录
- JWT Token认证
- 权限管理（普通用户/管理员）

### 2. 智能对话
- 多轮对话交互
- 基于RAG的知识检索
- 水利方案生成
- 对话历史保存

### 3. 知识库管理
- 水利规范、案例、数据管理
- 知识分类浏览
- 知识详情查看

### 4. 历史记录
- 对话历史查看
- 对话删除
- 对话详情展示

## 数据库设计

### users - 用户表
- user_id: 用户ID（主键）
- username: 用户名
- password: 密码（加密存储）
- role: 角色（0:普通用户 1:管理员）
- create_time: 创建时间

### dialogs - 对话表
- dialog_id: 对话ID（主键）
- user_id: 用户ID（外键）
- content: 对话内容（JSON格式）
- context: 上下文信息
- create_time: 创建时间

### knowledge - 知识库表
- know_id: 知识ID（主键）
- title: 标题
- type: 类型（规范/案例/数据）
- content: 内容
- status: 状态（0:草稿 1:已发布）
- create_time: 创建时间

### schemes - 方案表
- scheme_id: 方案ID（主键）
- user_id: 用户ID（外键）
- title: 标题
- content: 内容
- status: 状态（0:草稿 1:已完成）
- create_time: 创建时间

### logs - 日志表
- log_id: 日志ID（主键）
- user_id: 用户ID（外键）
- operation: 操作类型
- result: 结果（0:失败 1:成功）
- create_time: 创建时间

## API接口

### 认证接口
- POST /api/auth/register - 用户注册
- POST /api/auth/login - 用户登录

### 对话接口
- POST /api/chat/chat - 发送消息
- GET /api/chat/dialogs - 获取对话列表
- DELETE /api/chat/dialogs/{dialog_id} - 删除对话

### 知识库接口
- GET /api/knowledge/ - 获取知识列表
- GET /api/knowledge/{know_id} - 获取知识详情
- POST /api/knowledge/ - 创建知识（管理员）

## 注意事项

1. **环境配置**: 请确保正确配置 `.env` 文件中的数据库连接信息
2. **依赖安装**: Python依赖和Node.js依赖都需要正确安装
3. **端口占用**: 确保8000和3000端口未被占用
4. **数据库**: 需要先创建数据库并执行初始化脚本
5. **AI模型**: 当前使用简化的规则回复，实际部署需要配置真实的大模型API

## 开发说明

### 添加新的API路由
1. 在 `backend/app/api/routes/` 创建新的路由文件
2. 在 `backend/main.py` 中注册路由

### 添加新的前端页面
1. 在 `frontend/src/views/` 创建页面组件
2. 在 `frontend/src/router/index.js` 添加路由配置

### 数据库迁移
使用 Alembic 进行数据库迁移管理

## 许可证

MIT License
