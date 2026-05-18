@echo off
chcp 65001 >nul
echo ================================
echo 安装Python依赖
echo ================================
echo.

echo 正在安装核心依赖...
echo.

pip install fastapi==0.109.0
pip install uvicorn[standard]==0.27.0
pip install python-multipart==0.0.6
pip install sqlalchemy==2.0.25
pip install pymysql==1.1.0
pip install python-jose[cryptography]==3.3.0
pip install passlib[bcrypt]==1.7.4
pip install python-dotenv==1.0.0
pip install pydantic==2.5.3
pip install pydantic-settings==2.1.0
pip install python-docx==1.1.0

echo.
echo ================================
echo 安装完成！
echo ================================
echo.
echo 可以运行以下命令测试：
echo python test_backend.py
echo.
pause
