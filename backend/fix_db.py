"""
修复数据库表结构
"""
import pymysql

conn = pymysql.connect(
    host='localhost',
    port=3306,
    user='root',
    password='123456',
    database='smart_water',
    charset='utf8mb4'
)

cursor = conn.cursor()

try:
    # 添加 session_id 列
    print("添加 session_id 列...")
    cursor.execute("ALTER TABLE schemes ADD COLUMN session_id INT COMMENT '关联会话 ID'")
    print("✓ session_id 列添加成功")
except Exception as e:
    if "Duplicate column name" in str(e) or "1060" in str(e):
        print("✓ session_id 列已存在")
    else:
        print(f"✗ session_id 列添加失败：{e}")

try:
    # 添加外键约束
    print("添加 session_id 外键约束...")
    cursor.execute("ALTER TABLE schemes ADD FOREIGN KEY (session_id) REFERENCES scheme_sessions(session_id) ON DELETE SET NULL")
    print("✓ 外键约束添加成功")
except Exception as e:
    if "Duplicate key name" in str(e) or "1061" in str(e):
        print("✓ 外键约束已存在")
    else:
        print(f"✗ 外键约束添加失败：{e}")

try:
    # 添加 version 列
    print("添加 version 列...")
    cursor.execute("ALTER TABLE schemes ADD COLUMN version INT DEFAULT 1 COMMENT '版本号'")
    print("✓ version 列添加成功")
except Exception as e:
    if "Duplicate column name" in str(e) or "1060" in str(e):
        print("✓ version 列已存在")
    else:
        print(f"✗ version 列添加失败：{e}")

try:
    # 添加 is_final 列
    print("添加 is_final 列...")
    cursor.execute("ALTER TABLE schemes ADD COLUMN is_final INT DEFAULT 0 COMMENT '是否最终版 0:否 1:是'")
    print("✓ is_final 列添加成功")
except Exception as e:
    if "Duplicate column name" in str(e) or "1060" in str(e):
        print("✓ is_final 列已存在")
    else:
        print(f"✗ is_final 列添加失败：{e}")

conn.commit()
cursor.close()
conn.close()

print("\n✅ 数据库修复完成！请重启后端服务。")
