"""
修复数据库表结构
"""
import pymysql
from dotenv import load_dotenv
import os

load_dotenv('.env')

# 数据库配置
DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_PORT = int(os.getenv('DB_PORT', 3306))
DB_USER = os.getenv('DB_USER', 'root')
DB_PASSWORD = os.getenv('DB_PASSWORD', '')
DB_NAME = os.getenv('DB_NAME', 'smart_water')

def fix_database():
    """修复数据库表结构"""
    print(f"连接数据库 {DB_HOST}:{DB_PORT}/{DB_NAME}...")
    
    conn = pymysql.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        charset='utf8mb4'
    )
    
    cursor = conn.cursor()
    
    try:
        # 检查 schemes 表是否有 session_id 列
        cursor.execute("""
        SELECT COUNT(*) FROM information_schema.COLUMNS 
        WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'schemes' AND COLUMN_NAME = 'session_id'
        """, (DB_NAME,))
        
        if cursor.fetchone()[0] == 0:
            print("添加 session_id 列到 schemes 表...")
            cursor.execute("""
            ALTER TABLE schemes 
            ADD COLUMN session_id INT COMMENT '关联会话 ID'
            """)
            print("添加 session_id 列成功")
            
            # 添加外键约束
            cursor.execute("""
            ALTER TABLE schemes 
            ADD FOREIGN KEY (session_id) REFERENCES scheme_sessions(session_id) ON DELETE SET NULL
            """)
            print("添加外键约束成功")
        else:
            print("session_id 列已存在")
        
        # 检查 version 列
        cursor.execute("""
        SELECT COUNT(*) FROM information_schema.COLUMNS 
        WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'schemes' AND COLUMN_NAME = 'version'
        """, (DB_NAME,))
        
        if cursor.fetchone()[0] == 0:
            print("添加 version 列到 schemes 表...")
            cursor.execute("""
            ALTER TABLE schemes 
            ADD COLUMN version INT DEFAULT 1 COMMENT '版本号'
            """)
            print("添加 version 列成功")
        else:
            print("version 列已存在")
        
        # 检查 is_final 列
        cursor.execute("""
        SELECT COUNT(*) FROM information_schema.COLUMNS 
        WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'schemes' AND COLUMN_NAME = 'is_final'
        """, (DB_NAME,))
        
        if cursor.fetchone()[0] == 0:
            print("添加 is_final 列到 schemes 表...")
            cursor.execute("""
            ALTER TABLE schemes 
            ADD COLUMN is_final INT DEFAULT 0 COMMENT '是否最终版 0:否 1:是'
            """)
            print("添加 is_final 列成功")
        else:
            print("is_final 列已存在")
        
        conn.commit()
        print("\n✅ 数据库修复完成！")
        
    except Exception as e:
        conn.rollback()
        print(f"\n❌ 修复失败：{e}")
        raise
    finally:
        cursor.close()
        conn.close()

if __name__ == '__main__':
    fix_database()
