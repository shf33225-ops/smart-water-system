# MySQL 安装和配置指南

## 安装状态

✅ MySQL 8.4.8 正在通过 winget 自动安装...

## 安装完成后的配置步骤

### 1. 验证安装

安装完成后，打开命令提示符验证：

```bash
mysql --version
```

应该显示：`mysql  Ver 8.4.8 for Win64 on x86_64`

### 2. 启动MySQL服务

```bash
# 启动MySQL服务
net start MySQL84

# 或者通过服务管理器启动
# Win + R -> services.msc -> 找到MySQL84 -> 启动
```

### 3. 首次登录（设置root密码）

MySQL安装后会生成一个临时密码，需要修改：

```bash
# 登录MySQL（首次可能不需要密码或使用临时密码）
mysql -u root -p

# 如果提示输入密码，尝试直接回车或查看安装日志
```

### 4. 修改root密码

登录成功后，执行以下命令：

```sql
-- 修改root密码为 'password'（建议改成更安全的密码）
ALTER USER 'root'@'localhost' IDENTIFIED BY 'password';

-- 刷新权限
FLUSH PRIVILEGES;

-- 退出
EXIT;
```

### 5. 初始化智慧水利数据库

```bash
# 重新登录（使用新密码）
mysql -u root -p

# 在MySQL命令行中执行
source C:\Users\沈\Desktop\智慧水利应用\smart-water-system\database\init.sql

# 或者在Windows命令行中直接执行
mysql -u root -p < "C:\Users\沈\Desktop\智慧水利应用\smart-water-system\database\init.sql"
```

### 6. 验证数据库创建

```sql
-- 查看数据库
SHOW DATABASES;

-- 应该能看到 smart_water 数据库

-- 使用数据库
USE smart_water;

-- 查看表
SHOW TABLES;

-- 应该能看到：users, dialogs, knowledge, schemes, logs

-- 查看用户数据
SELECT * FROM users;

-- 应该能看到默认的admin账号
```

### 7. 配置后端连接

编辑 `backend/.env` 文件：

```env
DATABASE_URL=mysql+pymysql://root:password@localhost:3306/smart_water
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=password  # 改成你设置的密码
DB_NAME=smart_water
```

## 常见问题解决

### 问题1: 无法启动MySQL服务

**解决方案：**
1. 检查端口3306是否被占用
   ```bash
   netstat -ano | findstr :3306
   ```

2. 查看MySQL错误日志
   - 位置：`C:\ProgramData\MySQL\MySQL Server 8.4\Data\*.err`

3. 重新安装MySQL服务
   ```bash
   # 以管理员身份运行
   "C:\Program Files\MySQL\MySQL Server 8.4\bin\mysqld" --install MySQL84
   ```

### 问题2: 忘记root密码

**解决方案：**
1. 停止MySQL服务
   ```bash
   net stop MySQL84
   ```

2. 跳过权限验证启动
   ```bash
   mysqld --skip-grant-tables
   ```

3. 新开命令行窗口，无密码登录
   ```bash
   mysql -u root
   ```

4. 重置密码
   ```sql
   USE mysql;
   UPDATE user SET authentication_string='' WHERE user='root';
   FLUSH PRIVILEGES;
   ALTER USER 'root'@'localhost' IDENTIFIED BY 'new_password';
   EXIT;
   ```

5. 重启MySQL服务

### 问题3: 字符集问题

如果遇到中文乱码，修改MySQL配置文件 `my.ini`：

```ini
[mysqld]
character-set-server=utf8mb4
collation-server=utf8mb4_unicode_ci

[client]
default-character-set=utf8mb4
```

重启MySQL服务使配置生效。

## MySQL管理工具推荐

### 1. MySQL Workbench（官方工具）

```bash
winget install Oracle.MySQLWorkbench
```

### 2. Navicat（功能强大）

```bash
winget install PremiumSoft.NavicatMySQL
```

### 3. DBeaver（免费开源）

```bash
winget install DBeaver.DBeaver.Community
```

### 4. HeidiSQL（轻量级）

```bash
winget install HeidiSQL.HeidiSQL
```

## 快速测试连接

创建测试脚本 `test_mysql.py`：

```python
import pymysql

try:
    connection = pymysql.connect(
        host='localhost',
        user='root',
        password='password',  # 你的密码
        database='smart_water',
        charset='utf8mb4'
    )
    
    print("✅ MySQL连接成功！")
    
    with connection.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM users")
        result = cursor.fetchone()
        print(f"用户表中有 {result[0]} 条记录")
    
    connection.close()
    
except Exception as e:
    print(f"❌ 连接失败: {e}")
```

运行测试：
```bash
cd backend
python test_mysql.py
```

## 下一步

MySQL安装配置完成后：

1. ✅ 初始化数据库（执行 init.sql）
2. ✅ 配置后端 .env 文件
3. ✅ 安装Python依赖
4. ✅ 启动后端服务
5. ✅ 启动前端服务

然后就可以访问系统了！

## 安全建议

1. **修改默认密码**: 不要使用简单密码
2. **限制远程访问**: 如果不需要远程连接，只允许本地访问
3. **定期备份**: 设置自动备份任务
4. **更新MySQL**: 及时更新到最新版本

## 卸载MySQL（如果需要）

```bash
# 停止服务
net stop MySQL84

# 卸载
winget uninstall Oracle.MySQL

# 手动删除数据目录（可选）
# C:\ProgramData\MySQL
# C:\Program Files\MySQL
```
