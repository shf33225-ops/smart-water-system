import pymysql
import sys

sys.stdout = open('db_check.log', 'w', encoding='utf-8')
sys.stderr = open('db_check.log', 'a', encoding='utf-8')

print("Testing DB connection...")

try:
    conn = pymysql.connect(
        host='localhost', 
        user='root', 
        password='123456', 
        database='smart_water', 
        charset='utf8mb4'
    )
    print("Connected!")
    
    cursor = conn.cursor()
    
    cursor.execute('SHOW TABLES')
    tables = cursor.fetchall()
    print(f"Tables: {[t[0] for t in tables]}")
    
    cursor.execute('SELECT COUNT(*) FROM knowledge')
    count = cursor.fetchone()[0]
    print(f"Knowledge count: {count}")
    
    if count == 0:
        print("Inserting knowledge data...")
        cursor.execute('''INSERT INTO knowledge (know_id, title, type, content, status) VALUES
(1, '农田灌溉工程技术规范', '规范', '农田灌溉工程应遵循节水、高效、生态的原则', 1),
(2, '小型水库设计要点', '案例', '小型水库设计包括坝址选择、坝型确定', 1),
(3, '供水工程水质标准', '数据', '生活饮用水水质应符合GB 5749标准', 1)''')
        conn.commit()
        print(f"Inserted {cursor.rowcount} rows")
    
    cursor.execute('SELECT know_id, title FROM knowledge')
    for row in cursor.fetchall():
        print(f"  {row[0]}: {row[1]}")
    
    conn.close()
    print("Done!")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
