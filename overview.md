# LINE Notification Monitor & Backup System

## 專案目標
這是一個運行於 Windows 10/11 的本地端背景監控系統。透過擷取 Windows 作業系統的推播通知 (Toast Notifications)，無感攔截 LINE 的來訊內容，達成「不觸發已讀」的訊息備份。

## 系統架構
1. **通知攔截器 (Notification Listener):** - 使用 Python 的 `winsdk` (Windows Runtime API) 監聽系統通知。
   - 鎖定來源為 "LINE" 的通知，解析出「發送者 (Sender)」與「訊息內容 (Message)」。
2. **本地資料庫 (SQLite Database):**
   - 使用 `sqlite3` 將攔截到的訊息即時寫入本地資料庫，記錄精確時間。
3. **網頁儀表板 (Web Dashboard):**
   - 使用 `Flask` (或 `FastAPI`) 建立輕量級本地 Web Server。
   - 提供前端網頁，支援按發送者篩選、分頁(單頁顯示單日紀錄)、時間排序。
4. **即時轉發 (Telegram Bot Integration):**
   - 攔截到訊息的當下，非同步觸發 Telegram API，將訊息發送至指定的私人 TG 頻道/對話。

## 核心技術限制與聲明
- 本系統僅能攔截「接收」到的訊息，無法攔截使用者自身發出的訊息（因系統不會發送自身訊息的通知）。
- 本系統依賴 Windows 原生通知，LINE 電腦版必須設定為「提醒樣式：Windows」且開啟「顯示訊息內容」。