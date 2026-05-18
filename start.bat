@echo off
echo ================================
echo 智慧水利应用系统 - 启动脚本
echo ================================
echo.

echo [1/3] 检查环境...
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo 错误: 未找到Python，请先安装Python 3.8+
    pause
    exit /b 1
)

where node >nul 2>nul
if %errorlevel% neq 0 (
    echo 错误: 未找到Node.js，请先安装Node.js
    pause
    exit /b 1
)

echo 环境检查通过！
echo.

echo [2/3] 启动后端服务...
cd backend
start cmd /k "python main.py"
echo 后端服务启动中... (http://localhost:8000)
echo.

timeout /t 3 >nul

echo [3/3] 启动前端服务...
cd ..\frontend
start cmd /k "npm run dev"
echo 前端服务启动中... (http://localhost:3000)
echo.

echo ================================
echo 启动完成！
echo 后端API: http://localhost:8000
echo 前端界面: http://localhost:3000
echo API文档: http://localhost:8000/docs
echo ================================
echo.
echo 按任意键退出...
pause >nul
