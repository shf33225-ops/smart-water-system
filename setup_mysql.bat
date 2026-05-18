@echo off
chcp 65001 >nul
echo ================================
echo MySQL 配置向导
echo ================================
echo.

echo [1/4] 检查MySQL安装...
if not exist "C:\Program Files\MySQL\MySQL Server 8.4\bin\mysql.exe" (
    echo ❌ MySQL未找到，请先安装MySQL
    pause
    exit /b 1
)
echo ✅ MySQL已安装

echo.
echo [2/4] 检查MySQL服务...
sc query MySQL84 >nul 2>&1
if %errorlevel% neq 0 (
    echo ⚠️  MySQL服务未配置，正在配置...
    echo 请以管理员身份运行此脚本！
    pause
    exit /b 1
)

echo.
echo [3/4] 启动MySQL服务...
net start MySQL84 >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ MySQL服务已启动
) else (
    echo ⚠️  MySQL服务可能已在运行
)

echo.
echo [4/4] 初始化数据库...
echo.
echo 请输入MySQL root密码（首次安装可能为空，直接回车）：
set /p MYSQL_PASSWORD=

echo.
echo 正在初始化智慧水利数据库...
"C:\Program Files\MySQL\MySQL Server 8.4\bin\mysql.exe" -u root -p%MYSQL_PASSWORD% < database\init.sql

if %errorlevel% equ 0 (
    echo ✅ 数据库初始化成功！
    echo.
    echo 数据库信息：
    echo - 数据库名: smart_water
    echo - 默认账号: admin
    echo - 默认密码: admin123
    echo.
    echo 请修改 backend\.env 文件中的数据库密码
) else (
    echo ❌ 数据库初始化失败
    echo.
    echo 请手动执行以下命令：
    echo mysql -u root -p ^< database\init.sql
)

echo.
echo ================================
echo 配置完成！
echo ================================
pause
