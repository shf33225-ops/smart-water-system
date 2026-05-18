"""
测试后端基础功能
"""
import sys
import os

print("=" * 50)
print("测试后端环境")
print("=" * 50)

# 测试Python版本
print(f"\n✓ Python版本: {sys.version}")

# 测试导入核心库
try:
    import fastapi
    print(f"✓ FastAPI: {fastapi.__version__}")
except ImportError as e:
    print(f"✗ FastAPI导入失败: {e}")

try:
    import sqlalchemy
    print(f"✓ SQLAlchemy: {sqlalchemy.__version__}")
except ImportError as e:
    print(f"✗ SQLAlchemy导入失败: {e}")

try:
    import pymysql
    print(f"✓ PyMySQL: {pymysql.__version__}")
except ImportError as e:
    print(f"✗ PyMySQL导入失败: {e}")

try:
    import pydantic
    print(f"✓ Pydantic: {pydantic.__version__}")
except ImportError as e:
    print(f"✗ Pydantic导入失败: {e}")

# 测试环境变量
print("\n" + "=" * 50)
print("检查配置文件")
print("=" * 50)

if os.path.exists(".env"):
    print("✓ .env文件存在")
    from dotenv import load_dotenv
    load_dotenv()

    db_host = os.getenv("DB_HOST")
    db_name = os.getenv("DB_NAME")
    print(f"  数据库主机: {db_host}")
    print(f"  数据库名称: {db_name}")
else:
    print("✗ .env文件不存在")

# 测试数据库连接
print("\n" + "=" * 50)
print("测试数据库连接")
print("=" * 50)

try:
    import pymysql
    from dotenv import load_dotenv
    load_dotenv()

    connection = pymysql.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", "123456"),
        database=os.getenv("DB_NAME", "smart_water"),
        charset='utf8mb4'
    )

    print("✓ 数据库连接成功！")

    with connection.cursor() as cursor:
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        print(f"✓ 找到 {len(tables)} 张表:")
        for table in tables:
            print(f"  - {table[0]}")

    connection.close()

except Exception as e:
    print(f"✗ 数据库连接失败: {e}")
    print("\n请确保:")
    print("1. MySQL服务已启动 (net start MySQL84)")
    print("2. 已执行数据库初始化脚本 (init_database.bat)")
    print("3. .env文件中的密码正确")

print("\n" + "=" * 50)
print("测试完成")
print("=" * 50)
