# -*- coding: utf-8 -*-
"""
LINE Notification Monitor - 資料庫初始化模組
初始化 SQLite 資料庫與 messages 資料表
"""
import sqlite3
import os
from datetime import datetime

DB_NAME = "line_backup.db"


def get_db_path():
    """取得資料庫路徑（相對路徑，與主程式同目錄）"""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_dir, DB_NAME)


def init_database():
    """初始化資料庫與資料表"""
    db_path = get_db_path()
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # 建立 messages 資料表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME NOT NULL,
            date_str TEXT NOT NULL,
            sender TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at DATETIME NOT NULL DEFAULT (datetime('now', 'localtime'))
        )
    """)

    # 建立索引（date_str 與 sender，加速查詢）
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_date ON messages(date_str)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_sender ON messages(sender)")

    conn.commit()
    conn.close()
    print(f"[DB] 資料庫初始化完成：{db_path}")


def get_connection():
    """取得資料庫連線（供其他模組使用）"""
    return sqlite3.connect(get_db_path())


def insert_message(sender: str, content: str, timestamp: datetime = None):
    """寫入一筆訊息至資料庫"""
    if timestamp is None:
        timestamp = datetime.now()

    date_str = timestamp.strftime("%Y-%m-%d")

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO messages (timestamp, date_str, sender, content)
        VALUES (?, ?, ?, ?)
        """,
        (timestamp.strftime("%Y-%m-%d %H:%M:%S"), date_str, sender, content)
    )
    conn.commit()
    msg_id = cursor.lastrowid
    conn.close()
    return msg_id


def get_message_count():
    """取得訊息總筆數"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM messages")
    count = cursor.fetchone()[0]
    conn.close()
    return count


def get_today_count():
    """取得今日訊息筆數"""
    today = datetime.now().strftime("%Y-%m-%d")
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT COUNT(*) FROM messages WHERE date_str = ?",
        (today,)
    )
    count = cursor.fetchone()[0]
    conn.close()
    return count


def get_last_message():
    """取得最後收到的訊息（時間、發送者、內容）"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT timestamp, sender, content
        FROM messages
        ORDER BY timestamp DESC
        LIMIT 1
        """
    )
    row = cursor.fetchone()
    conn.close()
    if row:
        return {"timestamp": row[0], "sender": row[1], "content": row[2]}
    return None


def is_duplicate_db(sender: str, content: str) -> bool:
    """檢查資料庫最後一筆是否與傳入參數相同（30 秒內），是的話不回寫"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT timestamp, sender, content
        FROM messages
        ORDER BY timestamp DESC
        LIMIT 1
        """
    )
    row = cursor.fetchone()
    conn.close()
    if not row:
        return False
    last_ts, last_sender, last_content = row
    last_ts = datetime.strptime(last_ts, "%Y-%m-%d %H:%M:%S")
    if (last_sender == sender and last_content == content
            and (datetime.now() - last_ts).total_seconds() < 300):
        return True
    return False


if __name__ == "__main__":
    init_database()
    print(f"[DB] 目前總訊息數：{get_message_count()}")
    print(f"[DB] 今日訊息數：{get_today_count()}")
