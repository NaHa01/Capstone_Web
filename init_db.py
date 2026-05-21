import sqlite3

# 1. 데이터베이스 파일(lost_items.db) 생성 및 연결
conn = sqlite3.connect('lost_items.db')
cursor = conn.cursor()

# 2. 분실물 정보를 저장할 표(테이블) 만들기
cursor.execute('''
CREATE TABLE IF NOT EXISTS items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_name TEXT NOT NULL,
    confidence INTEGER NOT NULL,
    image_path TEXT NOT NULL,
    registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
''')

# 3. 저장하고 닫기
conn.commit()
conn.close()

print("✅ 데이터베이스(DB) 창고 생성 완료! 이제 분실물 기록을 영구적으로 저장할 수 있습니다.")