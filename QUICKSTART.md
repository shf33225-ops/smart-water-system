# 快速启动指南

## 当前配置

✅ MySQL密码已设置为: `123456`
✅ 后端配置文件已创建: `backend\.env`
✅ Python依赖正在安装中...

## 启动步骤

### 1. 初始化MySQL数据库

打开命令提示符，执行：

```bash
cd C:\Users\沈\Desktop\智慧水利应用\smart-water-system

"C:\Program Files\MySQL\MySQL Server 8.4\bin\mysql.exe" -u root -p123456 < database\init.sql
```

如果MySQL服务未启动，先启动服务：
```bash
net start MySQL84
```

### 2. 验证数据库

```bash
"C:\Program Files\MySQL\MySQL Server 8.4\bin\mysql.exe" -u root -p123456

# 在MySQL命令行中
SHOW DATABASES;
USE smart_water;
SHOW TABLES;
SELECT * FROM users;
EXIT;
```

应该能看到：
- 数据库: smart_water
- 5张表: users, dialogs, knowledge, schemes, logs
- 默认用户: admin (密码: admin123)

### 3. 安装前端依赖

```bash
cd frontend
npm install
```

### 4. 启动项目

#### 方式1: 使用启动脚本（推荐）

双击项目根目录的 `start.bat`

#### 方式2: 手动启动

**终端1 - 启动后端:**
```bash
cd backend
python main.py
```

**终端2 - 启动前端:**
```bash
cd frontend
npm run dev
```

### 5. 访问系统

- 🌐 前端界面: http://localhost:3000
- 🔧 后端API: http://localhost:8000
- 📚 API文档: http://localhost:8000/docs

### 6. 登录系统

- 用户名: `admin`
- 密码: `admin123`

## 常见问题

### Q: Python依赖安装失败

**解决方案:**
```bash
# 使用国内镜像源
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### Q: MySQL连接失败

**检查清单:**
1. MySQL服务是否启动: `net start MySQL84`
2. 密码是否正确: `123456`
3. 数据库是否已创建: 执行 `init.sql`

### Q: 前端无法连接后端

**解决方案:**
1. 确认后端已启动: http://localhost:8000
2. 检查控制台错误信息
3. 确认端口未被占用

## 项目功能

### 1. 智能对话
- 发送水利工程相关问题
- AI助手会基于知识库回答
- 支持多轮对话

### 2. 知识库
- 浏览水利规范、案例、数据
- 按类型筛选
- 查看详细内容

### 3. 历史记录
- 查看所有对话历史
- 删除不需要的记录
- 查看完整对话内容

## 下一步优化

1. **接入真实大模型**: 替换 `ai_service.py` 中的简化实现
2. **添加更多知识**: 在知识库中添加更多水利专业内容
3. **方案导出**: 实现Word/PDF导出功能
4. **用户管理**: 添加用户个人中心

## 技术支持

遇到问题请查看：
- README.md - 项目说明
- DEPLOY.md - 部署指南
- API文档 - http://localhost:8000/docs

祝使用愉快！🎉
