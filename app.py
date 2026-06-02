# -*- coding: utf-8 -*-
"""
LINE Notification Monitor - Flask Web 後端
提供 API 取得日期清單、發送者清單、訊息列表
"""
import os
from dotenv import load_dotenv
from datetime import datetime
from flask import Flask, request, jsonify, render_template

import database
import telegram_notifier

load_dotenv()

app = Flask(__name__)
app.config["JSON_AS_ASCII"] = False

# Flask port 從 .env 讀取，預設 3333
FLASK_PORT = int(os.getenv("FLASK_PORT", "3333"))


def get_db_path():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_dir, "line_backup.db")


def dict_from_row(row, columns):
    return dict(zip(columns, row))


# ====== 靜態頁面 ====== #
@app.route("/")
def index():
    return render_template("index.html")


# ====== API ====== #
@app.route("/api/dates")
def api_dates():
    """取得所有有訊息的日期清單（供前端建立按鈕），由新到舊排列"""
    conn = database.get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT DISTINCT date_str FROM messages ORDER BY date_str DESC"
    )
    dates = [row[0] for row in cursor.fetchall()]
    conn.close()
    return jsonify(dates)


@app.route("/api/senders")
def api_senders():
    """取得所有發送者清單（供前端建立下拉選單）"""
    conn = database.get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT DISTINCT sender FROM messages ORDER BY sender"
    )
    senders = [row[0] for row in cursor.fetchall()]
    conn.close()
    return jsonify(senders)


@app.route("/api/messages")
def api_messages():
    """
    根據篩選條件取得訊息列表
    參數：
      date_str   - 日期（YYYY-MM-DD）
      sender    - 發送者（可選）
      order     - asc / desc（預設 desc，由新到舊）
      limit     - 筆數上限（預設 100）
    """
    date_str = request.args.get("date_str")
    sender = request.args.get("sender")
    order = request.args.get("order", "desc").lower()
    limit = request.args.get("limit", 100, type=int)

    if order not in ("asc", "desc"):
        order = "desc"

    conn = database.get_connection()
    cursor = conn.cursor()

    # 組合查詢
    sql = "SELECT id, timestamp, sender, content FROM messages WHERE 1=1"
    params = []
    if date_str:
        sql += " AND date_str = ?"
        params.append(date_str)
    if sender:
        sql += " AND sender = ?"
        params.append(sender)

    sql += f" ORDER BY timestamp {order.upper()}"
    sql += " LIMIT ?"
    params.append(limit)

    cursor.execute(sql, params)
    columns = ["id", "timestamp", "sender", "content"]
    messages = [dict_from_row(row, columns) for row in cursor.fetchall()]
    conn.close()
    return jsonify(messages)


@app.route("/api/stats")
def api_stats():
    """取得統計資料：總筆數、今日筆數、最後收到時間"""
    total = database.get_message_count()
    today = database.get_today_count()
    last = database.get_last_message()
    return jsonify({
        "total": total,
        "today": today,
        "last_timestamp": last["timestamp"] if last else None,
        "last_sender": last["sender"] if last else None,
        "last_content": last["content"] if last else None,
    })


# ====== Telegram 測試 ====== #
@app.route("/api/test-telegram", methods=["POST"])
def api_test_telegram():
    success, msg = telegram_notifier.test_and_report()
    return jsonify({"ok": success, "message": msg})


# ====== 發送測試訊息（桌面應用程式呼叫用） ====== #
@app.route("/api/send-test", methods=["GET"])
def api_send_test():
    """觸發 Telegram 測試訊息"""
    success, msg = telegram_notifier.test_and_report()
    return jsonify({"ok": success, "message": msg})


if __name__ == "__main__":
    database.init_database()
    print(f"[Flask] 啟動中，請開啟瀏覽器存取 http://127.0.0.1:{FLASK_PORT}")
    app.run(host="127.0.0.1", port=FLASK_PORT, debug=False)
