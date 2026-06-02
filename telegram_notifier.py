# -*- coding: utf-8 -*-
"""
LINE Notification Monitor - Telegram 通知轉發模組
將 LINE 訊息（發送者 + 內容）轉發至指定的 Telegram Bot 與 Chat ID
"""
import os
import requests
from datetime import datetime
from dotenv import load_dotenv

# 載入 .env
load_dotenv()

TG_BOT_TOKEN = os.getenv("TG_BOT_TOKEN", "")
TG_CHAT_ID = os.getenv("TG_CHAT_ID", "")
TG_ENABLED = os.getenv("TG_FORWARD_ENABLED", "1") == "1"

# API 端點
def get_tg_api_base():
    """動態產生 Telegram API Base URL（每次請求時讀取 .env）"""
    token = os.getenv("TG_BOT_TOKEN", "")
    return f"https://api.telegram.org/bot{token}"


def is_configured():
    """檢查 Telegram 設定是否已完成（Token 與 Chat ID 皆已填寫）"""
    return bool(TG_BOT_TOKEN and TG_CHAT_ID)


def send_message(text: str, parse_mode: str = "Markdown"):
    """
    發送訊息至 Telegram
    回傳 (success: bool, response: str)
    """
    if not TG_ENABLED or not is_configured():
        return False, "Telegram 轉發功能未啟用或設定不完整"

    url = f"{get_tg_api_base()}/sendMessage"
    payload = {
        "chat_id": TG_CHAT_ID,
        "text": text,
        "parse_mode": parse_mode,
    }

    try:
        resp = requests.post(url, json=payload, timeout=10)
        data = resp.json()
        if data.get("ok"):
            return True, "訊息已發送"
        else:
            return False, data.get("description", "发送失败")
    except requests.exceptions.RequestException as e:
        return False, f"連線失敗：{e}"


def send_line_message(sender: str, content: str, timestamp: datetime = None):
    """
    發送 LINE 訊息至 Telegram，格式化輸出
    sender: 發送者名稱
    content: 訊息內容
    timestamp: 訊息時間（可選）
    """
    if timestamp is None:
        timestamp = datetime.now()

    time_str = timestamp.strftime("%Y-%m-%d %H:%M:%S")

    text = (
        f"📩 *LINE 訊息收到*\n"
        f"⏰ {time_str}\n"
        f"👤 發送者：{sender}\n"
        f"💬 內容：{content}"
    )

    return send_message(text)


def send_test_message():
    """
    發送測試訊息，驗證 Bot 與 Chat ID 是否設定正確
    回傳 (success: bool, message: str)
    """
    return send_message(
        "✅ *LINE 訊息備份系統 - 連線測試成功！*\n"
        "📱 您的 Telegram Bot 設定無誤，已可接收 LINE 訊息通知。",
        parse_mode="Markdown",
    )


def test_and_report():
    """執行連線測試並回傳詳細結果"""
    if not is_configured():
        return False, "尚未填寫 TG_BOT_TOKEN 或 TG_CHAT_ID，請先完成四、Telegram Bot 初始化設定"

    success, msg = send_test_message()
    return success, msg
