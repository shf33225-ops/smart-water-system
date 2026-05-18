# 🚀 启动前检查清单

## ✅ 已完成的准备工作

- [x] MySQL 8.4.8 已安装
- [x] Python依赖已安装
- [x] 配置文件已创建 (backend\.env)
- [x] 项目代码已完成

## 📋 启动步骤（按顺序执行）

### 步骤1: 启动MySQL服务

打开命令提示符（**以管理员身份**），执行：

```bash
net start MySQL84
```

如果提示"服务已启动"或"服务正在运行"，说明MySQL已经在运行了。

### 步骤2: 初始化数据库

**方式1: 使用快捷脚本（推荐）**

双击运行：
```
C:\Users\沈\Desktop\智慧水利应用\smart-water-system\init_database.bat
```

**方式2: 手动执行**

```bash
cd C:\Users\沈\Desktop\智慧水利应用\smart-water-system

"C:\Program Files\MySQL\MySQL Server 8.4\bin\mysql.exe" -u root -p123456 < database\init.sql
```

成功后应该看到：
- ✅ 数据库 smart_water 已创建
- ✅ 5张表已创建
- ✅ 默认数据已插入

### 步骤3: 测试后端环境

```bash
cd backend
python test_backend.py
```

应该看到：
- ✓ 所有库导入成功
- ✓ 数据库连接成功
- ✓ 找到5张表

### 步骤4: 安装前端依赖

```bash
cd frontend
npm install
```

这一步可能需要几分钟，请耐心等待。

### 步骤5: 启动项目

**方式1: 使用启动脚本（推荐）**

双击项目根目录的 `start.bat`

**方式2: 手动启动**

打开两个命令行窗口：

**窗口1 - 启动后端:**
```bash
cd C:\Users\沈\Desktop\智慧水利应用\smart-water-system\backend
python main.py
```

看到以下信息说明启动成功：
```
INFO:     Started server process
INFO:     Uvicorn running on http://0.0.0.0:8000
```

**窗口2 - 启动前端:**
```bash
cd C:\Users\沈\Desktop\智慧水利应用\smart-water-system\frontend
npm run dev
```

看到以下信息说明启动成功：
```
VITE ready in xxx ms
Local: http://localhost:3000/
```

### 步骤6: 访问系统

在浏览器中打开：

- 🌐 **前端界面**: http://localhost:3000
- 🔧 **后端API**: http://localhost:8000
- 📚 **API文档**: http://localhost:8000/docs

### 步骤7: 登录系统

使用默认账号登录：
- **用户名**: `admin`
- **密码**: `admin123`

## 🎯 功能测试

登录后可以测试以下功能：

### 1. 智能对话
- 点击"智能对话"菜单
- 输入问题，例如："设计一个小型农田灌溉方案"
- 查看AI助手的回复

### 2. 知识库
- 点击"知识库"菜单
- 浏览水利规范、案例、数据
- 点击卡片查看详细内容

### 3. 历史记录
- 点击"历史记录"菜单
- 查看所有对话历史
- 可以删除不需要的记录

## ❓ 常见问题

### Q1: MySQL服务启动失败

**解决方案:**
```bash
# 检查MySQL是否已安装
dir "C:\Program Files\MySQL\MySQL Server 8.4"

# 如果存在，尝试重新安装服务
cd "C:\Program Files\MySQL\MySQL Server 8.4\bin"
mysqld --install MySQL84
net start MySQL84
```

### Q2: 数据库连接失败

**检查清单:**
1. MySQL服务是否启动: `net start MySQL84`
2. 密码是否正确: 默认是 `123456`
3. 数据库是否已创建: 运行 `init_database.bat`

**测试连接:**
```bash
"C:\Program Files\MySQL\MySQL Server 8.4\bin\mysql.exe" -u root -p123456
```

### Q3: 后端启动失败

**可能原因:**
1. 端口8000被占用
2. Python依赖未安装完整
3. 数据库连接失败

**解决方案:**
```bash
# 重新安装依赖
cd backend
pip install -r requirements.txt

# 测试环境
python test_backend.py
```

### Q4: 前端启动失败

**可能原因:**
1. Node.js未安装
2. npm依赖未安装
3. 端口3000被占用

**解决方案:**
```bash
# 检查Node.js
node --version
npm --version

# 重新安装依赖
cd frontend
npm install

# 清除缓存后重试
npm cache clean --force
npm install
```

### Q5: 前端无法连接后端

**检查清单:**
1. 后端是否已启动: 访问 http://localhost:8000
2. 浏览器控制台是否有错误
3. 检查 `frontend/vite.config.js` 中的proxy配置

## 📞 获取帮助

如果遇到问题：

1. 查看 **README.md** - 项目说明
2. 查看 **DEPLOY.md** - 详细部署指南
3. 查看 **API文档** - http://localhost:8000/docs
4. 运行 **test_backend.py** - 诊断后端问题

## 🎉 成功标志

当你看到以下内容时，说明系统已成功运行：

- ✅ 后端控制台显示: `Uvicorn running on http://0.0.0.0:8000`
- ✅ 前端控制台显示: `Local: http://localhost:3000/`
- ✅ 浏览器可以打开登录页面
- ✅ 可以成功登录并使用各项功能

祝你使用愉快！🎊
