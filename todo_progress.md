# 專案開發進度表

## Phase 1: 核心通知攔截與 DB 寫入
- [x] 初始化 SQLite 資料庫與資料表 (`line_backup.db`)
- [x] 撰寫 `listener.py`，使用 `winsdk` 請求讀取通知權限
- [x] 實作監聽迴圈，成功抓取 LINE 的標題(發送者)與內文
- [x] 將抓取到的資料存入 SQLite
- [x] 建立 `.env` 處理基礎設定參數
- [x] 三層去重機制（notification ID / Signal 指紋 / DB 查詢）

## Phase 2: Telegram Bot 整合
- [x] 在 `.env` 加入 `TG_BOT_TOKEN` 與 `TG_CHAT_ID`
- [x] 實作 `telegram_notifier.py`
- [x] 將 TG 轉發功能整合進 `listener.py` 中，確保資料庫寫入後觸發轉發
- [x] 去重機制避免同一訊息發送多次 TG

## Phase 3: Web Dashboard 開發 (Backend)
- [x] 建立 Flask 應用程式 (`app.py`)
- [x] 實作 API/Route: 撈取所有日期清單 (供前端建立按鈕/分頁)
- [x] 實作 API/Route: 撈取所有發送者清單 (供前端建立下拉選單)
- [x] 實作 API/Route: 根據 `date_str`, `sender`, 排序方式，向 SQLite 撈取訊息資料
- [x] 動態設定 Flask port（從 .env 的 FLASK_PORT 讀取，預設 3333）

## Phase 4: Web Dashboard 開發 (Frontend)
- [x] 建立 `templates/index.html`
- [x] 實作 UI：日期切換按鈕 (一頁顯示一個日期)
- [x] 實作 UI：發送者過濾器 (Dropdown)
- [x] 實作 UI：時間排序按鈕
- [x] 實作 UI：以表格或對話泡泡的形式顯示 `時間`、`發送者`、`訊息內容`

## Phase 5: 打包與背景執行部署
- [ ] 撰寫 `.bat` 或 `.vbs` 腳本，讓程式可以開機背景無感啟動
- [x] 完成 `deployment_backup.md` 教學
- [ ] 包裝成 .exe 交付客戶（使用 PyInstaller）

## 待修復 / 優化事項
- [ ] Activity Log 在快速訊息時可能来不及更新
- [ ] 系統托盤功能（目前採 with draw 模擬，可改用 pystray）
- [ ] 開機自動執行功能（使用者需求，暂不實作）
