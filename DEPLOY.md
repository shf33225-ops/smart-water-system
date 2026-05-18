# 部署指南

## 环境要求

- Python 3.8+
- Node.js 16+
- MySQL 8.0+
- 4GB+ RAM
- 10GB+ 磁盘空间

## 详细部署步骤

### 1. 安装MySQL数据库

1. 下载并安装MySQL 8.0
2. 启动MySQL服务
3. 创建数据库用户（如果需要）

```sql
CREATE USER 'wateruser'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON smart_water.* TO 'wateruser'@'localhost';
FLUSH PRIVILEGES;
```

### 2. 初始化数据库

```bash
# 方式1: 使用MySQL命令行
mysql -u root -p < database/init.sql

# 方式2: 使用MySQL Workbench
# 打开 database/init.sql 文件并执行
```

### 3. 配置后端

```bash
cd backend

# 创建虚拟环境（推荐）
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件，修改以下配置：
# - DATABASE_URL: 数据库连接字符串
# - DB_PASSWORD: 数据库密码
# - SECRET_KEY: JWT密钥（建议生成随机字符串）
```

生成SECRET_KEY的方法：
```python
import secrets
print(secrets.token_urlsafe(32))
```

### 4. 配置前端

```bash
cd frontend

# 安装依赖
npm install

# 如果安装慢，可以使用国内镜像
npm install --registry=https://registry.npmmirror.com
```

### 5. 启动服务

#### 方式1: 使用启动脚本（Windows）

```bash
# 在项目根目录双击运行
start.bat
```

#### 方式2: 手动启动

**启动后端:**
```bash
cd backend
python main.py
```

**启动前端:**
```bash
cd frontend
npm run dev
```

### 6. 访问系统

- 前端地址: http://localhost:3000
- 后端API: http://localhost:8000
- API文档: http://localhost:8000/docs

默认管理员账号:
- 用户名: admin
- 密码: admin123

## 生产环境部署

### 后端部署

1. **使用Gunicorn + Uvicorn**

```bash
pip install gunicorn

# 启动命令
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
```

2. **使用Nginx反向代理**

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location /api {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location / {
        root /path/to/frontend/dist;
        try_files $uri $uri/ /index.html;
    }
}
```

### 前端部署

```bash
cd frontend

# 构建生产版本
npm run build

# dist目录即为构建产物，部署到Nginx或其他Web服务器
```

### 数据库优化

1. **创建索引**（已在init.sql中包含）
2. **定期备份**

```bash
# 备份数据库
mysqldump -u root -p smart_water > backup_$(date +%Y%m%d).sql

# 恢复数据库
mysql -u root -p smart_water < backup_20240411.sql
```

### 安全建议

1. **修改默认密码**: 登录后立即修改admin账号密码
2. **使用HTTPS**: 配置SSL证书
3. **限制访问**: 配置防火墙规则
4. **定期更新**: 及时更新依赖包
5. **日志监控**: 配置日志收集和监控

## 常见问题

### 1. 数据库连接失败

检查：
- MySQL服务是否启动
- 数据库用户名密码是否正确
- 数据库是否已创建
- .env文件配置是否正确

### 2. 前端无法连接后端

检查：
- 后端服务是否启动
- 端口是否被占用
- 防火墙是否阻止
- vite.config.js中的proxy配置

### 3. 依赖安装失败

解决方案：
- 使用国内镜像源
- 检查Python/Node版本
- 清除缓存后重试

### 4. 向量库加载失败

这是正常的，因为初始没有向量数据。系统会在添加知识时自动创建向量库。

## 性能优化

1. **数据库连接池**: 已配置SQLAlchemy连接池
2. **前端缓存**: 使用Nginx配置静态资源缓存
3. **API缓存**: 可以使用Redis缓存频繁查询的数据
4. **CDN加速**: 静态资源使用CDN

## 监控和维护

1. **日志查看**
   - 后端日志: 控制台输出
   - 前端日志: 浏览器控制台

2. **性能监控**
   - 使用Prometheus + Grafana
   - 监控CPU、内存、数据库连接数

3. **定期维护**
   - 清理过期日志
   - 优化数据库表
   - 更新依赖包

## 技术支持

如遇到问题，请检查：
1. README.md - 项目说明
2. API文档 - http://localhost:8000/docs
3. 日志输出 - 查看错误信息
