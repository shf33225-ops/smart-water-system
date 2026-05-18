"""
数据库迁移脚本 - 添加方案生成相关表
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

def migrate():
    """执行数据库迁移"""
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
        # 创建方案会话表
        print("创建 scheme_sessions 表...")
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS scheme_sessions (
            session_id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            scheme_type VARCHAR(50) COMMENT '方案类型：灌溉/供水/水库/排水',
            status VARCHAR(20) DEFAULT 'collecting' COMMENT '状态：collecting/outline_confirming/generating/completed',
            current_stage INT DEFAULT 1 COMMENT '当前阶段：1-类型识别 2-参数收集 3-大纲确认 4-内容生成 5-评审修改 6-定稿',
            title VARCHAR(200) COMMENT '方案标题',
            outline TEXT COMMENT '方案大纲 JSON',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
            INDEX idx_user_id (user_id),
            INDEX idx_status (status)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='方案会话表'
        """)
        
        # 创建方案参数表
        print("创建 scheme_parameters 表...")
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS scheme_parameters (
            param_id INT AUTO_INCREMENT PRIMARY KEY,
            session_id INT NOT NULL,
            param_name VARCHAR(100) NOT NULL COMMENT '参数名',
            param_value TEXT COMMENT '参数值',
            param_unit VARCHAR(20) COMMENT '单位',
            is_confirmed TINYINT(1) DEFAULT 0 COMMENT '是否已确认',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (session_id) REFERENCES scheme_sessions(session_id) ON DELETE CASCADE,
            INDEX idx_session_id (session_id)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='方案参数表'
        """)
        
        # 修改 schemes 表添加新字段
        print("修改 schemes 表...")
        
        # 检查 session_id 列是否存在
        cursor.execute("""
        SELECT COUNT(*) FROM information_schema.COLUMNS 
        WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'schemes' AND COLUMN_NAME = 'session_id'
        """, (DB_NAME,))
        if cursor.fetchone()[0] == 0:
            cursor.execute("ALTER TABLE schemes ADD COLUMN session_id INT COMMENT '关联会话 ID'")
            cursor.execute("ALTER TABLE schemes ADD FOREIGN KEY (session_id) REFERENCES scheme_sessions(session_id) ON DELETE SET NULL")
            print("  添加 session_id 列")
        
        # 检查 version 列是否存在
        cursor.execute("""
        SELECT COUNT(*) FROM information_schema.COLUMNS 
        WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'schemes' AND COLUMN_NAME = 'version'
        """, (DB_NAME,))
        if cursor.fetchone()[0] == 0:
            cursor.execute("ALTER TABLE schemes ADD COLUMN version INT DEFAULT 1 COMMENT '版本号'")
            print("  添加 version 列")
        
        # 检查 is_final 列是否存在
        cursor.execute("""
        SELECT COUNT(*) FROM information_schema.COLUMNS 
        WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'schemes' AND COLUMN_NAME = 'is_final'
        """, (DB_NAME,))
        if cursor.fetchone()[0] == 0:
            cursor.execute("ALTER TABLE schemes ADD COLUMN is_final INT DEFAULT 0 COMMENT '是否最终版 0:否 1:是'")
            print("  添加 is_final 列")
        
        conn.commit()
        print("\n✅ 数据库迁移完成！")
        
    except Exception as e:
        conn.rollback()
        print(f"\n❌ 迁移失败：{e}")
        raise
    finally:
        cursor.close()
        conn.close()

if __name__ == '__main__':
    migrate()
