@echo off
set PATH=C:\Program Files\nodejs;%PATH%
set PYTHON=D:\anaconda3\python.exe

echo ================================
echo 智慧水利应用系统 - 启动脚本
echo ================================
echo.

echo [1/2] 启动后端服务...
cd /d "%~dp0backend"
start "智慧水利 - 后端" cmd /c "%PYTHON% main.py"
echo 后端服务启动中... (http://localhost:8000)
echo.

timeout /t 3 /nobreak >nul

echo [2/2] 启动前端服务...
cd /d "%~dp0frontend"
start "智慧水利 - 前端" cmd /c "node node_modules/vite/bin/vite.js --host 0.0.0.0 --port 3000"
echo 前端服务启动中... (http://localhost:3000)
echo.

echo ================================
echo 启动完成！
echo 后端API: http://localhost:8000
echo 前端界面: http://localhost:3000
echo API文档: http://localhost:8000/docs
echo ================================
echo.
timeout /t 5 /nobreak >nul
curl -s http://localhost:8000/health >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] 后端运行正常
) else (
    echo [WARN] 后端可能未正常启动
)

curl -s -o nul -w "%%{http_code}" http://localhost:3000/ 2>nul | findstr "200" >nul
if %errorlevel% equ 0 (
    echo [OK] 前端运行正常
) else (
    echo [WARN] 前端可能未正常启动
)

echo.
echo 按任意键退出...
pause >nul
