@echo off
chcp 65001 >nul
echo ================================
echo 初始化智慧水利数据库
echo ================================
echo.

echo 正在连接MySQL并初始化数据库...
echo 密码: 123456
echo.

"C:\Program Files\MySQL\MySQL Server 8.4\bin\mysql.exe" -u root -p123456 < database\init.sql

if %errorlevel% equ 0 (
    echo.
    echo ✅ 数据库初始化成功！
    echo.
    echo 数据库信息：
    echo - 数据库名: smart_water
    echo - 表数量: 5张 (users, dialogs, knowledge, schemes, logs)
    echo - 默认账号: admin
    echo - 默认密码: admin123
    echo.
    echo 可以开始启动项目了！
) else (
    echo.
    echo ❌ 数据库初始化失败
    echo.
    echo 可能的原因：
    echo 1. MySQL服务未启动 (运行: net start MySQL84)
    echo 2. 密码不正确
    echo 3. MySQL未正确安装
    echo.
    echo 请检查后重试
)

echo.
pause
