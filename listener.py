# -*- coding: utf-8 -*-
"""
LINE Notification Monitor - 通知監聽模組
使用 winsdk (Windows Runtime API) 攔截系統通知，過濾 LINE 訊息並寫入資料庫

去重策略（依序檢查，任一通過即跳過）：
1. Signal 指紋去重：5 分鐘內同 (sender, content[:20]) 指紋不重複寫入
2. DB 去重：資料庫最後一筆在 5 分鐘內相同 sender+content 不重複寫入
（不對 notification ID 做去重，因為 Windows 通知櫟會自行消失）
"""
import asyncio
import threading
from datetime import datetime
from winsdk.windows.ui.notifications.management import UserNotificationListener, UserNotificationListenerAccessStatus
from winsdk.windows.ui.notifications import NotificationKinds

import database
import telegram_notifier

_is_running = False
_debug_mode = False
_callback = None
_debug_callback = None

# 去重資料結構：{sig: timestamp}
_seen_signatures = {}  # {(sender, content[:20]): timestamp}


def extract_notification_text(notification):
    """從 UserNotification 中取出 sender, body"""
    try:
        toast = notification.notification
        vis = toast.visual
        bs = vis.bindings
        binding = bs.get_at(0)
        elems = binding.get_text_elements()
        if elems.size < 1:
            return None, None
        texts = [elems.get_at(j).text for j in range(elems.size)]
        sender = texts[0] if len(texts) >= 1 else ""
        body = texts[1] if len(texts) >= 2 else ""
        return sender, body
    except Exception:
        return None, None


def normalize_content(sender, body):
    """正規化並取出 sender / content"""
    sender = (sender or "").strip()
    body = (body or "").strip()
    content = body if body else sender
    if len(content) < 1:
        return None, None
    return sender, content


def is_in_memory_dedup(sender, content):
    """Signal 去重：5 分鐘窗口"""
    global _seen_signatures
    now = datetime.now()
    sig = (sender, (content or "")[:20])
    expired = [k for k, t in list(_seen_signatures.items())
              if (now - t).total_seconds() > 300]
    for k in expired:
        del _seen_signatures[k]
    if sig in _seen_signatures:
        return True
    _seen_signatures[sig] = now
    return False


async def notification_loop():
    global _is_running, _callback, _debug_callback
    global _seen_signatures

    listener = UserNotificationListener.current

    try:
        status = await listener.request_access_async()
        status_text = {
            UserNotificationListenerAccessStatus.ALLOWED: "已授權",
            UserNotificationListenerAccessStatus.DENIED: "被拒絕",
            UserNotificationListenerAccessStatus.UNSPECIFIED: "未指定",
        }.get(status, str(status))
        if _debug_callback:
            _debug_callback(f"[Listener] 通知權限狀態：{status_text}")
    except Exception as e:
        if _debug_callback:
            _debug_callback(f"[Listener] 請求權限失敗：{e}")
        return

    # ---- 主要輪詢迴圈（每 2 秒）----
    while _is_running:
        try:
            notifications = await listener.get_notifications_async(NotificationKinds.TOAST)

            for i in range(notifications.size):
                try:
                    notif = notifications.get_at(i)
                    if not notif.app_info:
                        continue

                    app_id = notif.app_info.app_user_model_id or ""
                    if "LINE" not in app_id.upper():
                        continue

                    sender, body = extract_notification_text(notif)
                    sender, content = normalize_content(sender, body)
                    if not sender and not content:
                        continue

                    # Signal 去重（5 分鐘）
                    if is_in_memory_dedup(sender, content):
                        try:
                            listener.remove_notification(notif.id)
                        except Exception:
                            pass
                        continue

                    # DB 去重
                    if database.is_duplicate_db(sender, content):
                        try:
                            listener.remove_notification(notif.id)
                        except Exception:
                            pass
                        if _debug_callback:
                            _debug_callback(f"[Listener] 去重（DB）：{sender}｜{content[:20]}")
                        continue

                    timestamp = datetime.now()
                    msg_id = database.insert_message(sender, content, timestamp)
                    telegram_notifier.send_line_message(sender, content, timestamp)
                    # 處理完畢後從 Windows 通知佇列移除，避免下一輪重複撈到
                    try:
                        listener.remove_notification(notif.id)
                    except Exception:
                        pass

                    if _debug_callback:
                        _debug_callback(f"[Listener] 寫入 #{msg_id}｜{sender}｜{content[:20]}")
                    if _callback:
                        _callback(sender, content, timestamp)

                except Exception as e:
                    if _debug_callback:
                        _debug_callback(f"[Listener] 處理通知失敗：{e}")

        except asyncio.TimeoutError:
            pass
        except Exception as e:
            if _debug_callback:
                _debug_callback(f"[Listener] 查詢錯誤：{e}")

        await asyncio.sleep(2.0)


def start(debug=False, callback=None, debug_callback=None):
    global _is_running, _debug_mode, _callback, _debug_callback
    global _seen_signatures

    if _is_running:
        return

    _is_running = True
    _debug_mode = debug
    _callback = callback
    _debug_callback = debug_callback
    _seen_signatures.clear()

    def thread_target():
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(notification_loop())
        finally:
            loop.close()

    t = threading.Thread(target=thread_target, daemon=True)
    t.start()
    if debug_callback:
        debug_callback("[Listener] 監控執行緒已啟動")


def stop(debug_callback=None):
    global _is_running
    _is_running = False
    cb = debug_callback or _debug_callback
    if cb:
        cb("[Listener] 監控執行緒已停止")


def is_running():
    return _is_running


def is_debug_mode():
    return _debug_mode