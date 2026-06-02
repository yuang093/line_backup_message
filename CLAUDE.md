# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 專案概覽

LINE Notification Monitor — Windows 10/11 本地背景監控系統，透過 `winsdk` 攔截系統推播通知，自動備份 LINE 文字訊息至 SQLite，並即時轉發至 Telegram。

---

## 常用執行指令

```bash
# 桌面應用程式（主要進入點）
python main_gui.py

# Flask 網頁（歷史紀錄查詢）
python app.py

# 通知監控（純命令列模式）
python listener.py

# PyInstaller 打包（需在 PowerShell 中執行）
build.bat
```

---

## 核心模組架構

| 檔案 | 職責 |
|------|------|
| `main_gui.py` | CTkinter 桌面 GUI，負責授權驗證、狀態顯示、操作按鈕 |
| `_license.py` | 硬體指紋 + 密碼驗證（密碼：`yuang093`），驗證成功寫入 `license.dat` |
| `listener.py` | winsdk `UserNotificationListener` 輪詢，每 2 秒檢查通知佇列，寫入 DB 並觸發 TG |
| `database.py` | SQLite CRUD，`is_duplicate_db()` 用於去重查詢 |
| `telegram_notifier.py` | Telegram Bot 轉發，`get_tg_api_base()` 動態讀取 `.env` |
| `app.py` | Flask 後端，port 從 `.env` 的 `FLASK_PORT` 讀取（預設 3333）|
| `templates/index.html` | Bootstrap 5 前端，日期按鈕 / 發送者下拉 / 排序 |

---

## 重要技術行為

### winsdk notification 行為
- `UserNotificationListener.current` 是**屬性**（非方法），不需要括號
- `listener.get_notifications_async()` 回傳 `IAsyncOperation`，需用 `await` 取結果
- **通知佇列會隨時間消失**：`notification.id` 去重不可靠，訊息處理完畢需主動呼叫 `listener.remove_notification(id)` 刪除該通知

### 去重三層機制
1. **Signal 去重**（記憶體）：`(sender, content[:20])` 指紋，5 分鐘內相同不回寫
2. **DB 去重**：查詢資料庫最後一筆，5 分鐘內相同不回寫
3. **Windows 佇列清理**：每處理一筆（無論寫入或跳過）都呼叫 `remove_notification(id)`，避免下一輪重複撈到

### 授權驗證流程
- 首次執行：無 `license.dat` → 彈密碼框（只能輸入英數 `a-zA-Z0-9`，星號顯示）→ 正確則寫入指紋
- 同台電腦：已有 `license.dat` 且指紋吻合 → 直接進入主程式
- 複製到別台：無法通過驗證，程式直接結束

### 資料庫
- 位置：`line_backup.db`（相對路徑，與 exe 同目錄）
- 資料表：`messages`（id, timestamp, date_str, sender, content, created_at）
- `date_str` 與 `sender` 欄位有索引

### .env 設定（`.env` 為敏感檔案，勿 commit）
```
TG_BOT_TOKEN=8361264189:AAEMAVIAYRd3P5KsywNuFbI7ByOvtNOOGvs
TG_CHAT_ID=990499556
FLASK_PORT=3333
```

---

## 依賴套件

```
flask>=3.0.0
winsdk>=1.0.0
python-dotenv>=1.0.0
requests>=2.31.0
customtkinter>=0.40.0
```

---

## Flask API 路由

| 路由 | 說明 |
|------|------|
| `GET /` | 前端頁面 |
| `GET /api/dates` | 所有有訊息的日期列表（由新到舊）|
| `GET /api/senders` | 所有發送者列表 |
| `GET /api/messages?date_str=&sender=&order=` | 依條件查詢訊息（order=asc/desc）|
| `GET /api/stats` | 總筆數、今日筆數、最後收到時間 |
| `POST /api/test-telegram` | 測試 TG Bot 連線 |

---

## 打包流程

```bash
build.bat
```
輸出：`dist\LINE_訊息備份系統\LINE_訊息備份系統.exe`

---

## 已知限制

- 僅支援 Windows 10/11
- 僅支援純文字訊息（圖片、語音、貼圖無法攔截）
- LINE 電腦版需設定為「提醒樣式：Windows」並開啟「顯示訊息內容」
- 同一帳號同一時間僅能在一台電腦登入