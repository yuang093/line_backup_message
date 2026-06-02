# LINE 訊息背景自動備份系統

透過 Windows 系統通知監聽，自動備份 LINE 電腦版收到的文字訊息至本地 SQLite 資料庫，並即時轉發至 Telegram Bot。

---

## 功能特色

- **零已讀監控** — 從系統層級攔截通知，不會觸發 LINE 已讀狀態
- **防收回 / 防刪除** — 訊息一到達即寫入資料庫，即使對方收回或刪除也不受影響
- **Telegram 即時轉發** — LINE 收到新訊息時，同步發送至你的 Telegram Bot
- **本地網頁查詢** — 透過瀏覽器查看所有歷史備份訊息（支援日期、發送者篩選與排序）
- **單機授權驗證** — 硬體指紋綁定，程式複製到其他電腦無法執行

---

## 系統需求

- Windows 10 或 Windows 11
- Python 3.10+（若直接執行 exe 則無需安裝 Python）
- LINE 電腦版已登入，並設定為「提醒樣式：Windows」+ 開啟「顯示訊息內容」

---

## 快速啟動

### 方式一：執行封裝好的 exe（推薦）

1. 複製 `dist\LINE_訊息備份系統\` 資料夾至你的電腦
2. 雙擊 `LINE_訊息備份系統.exe` 即可啟動
3. 首次執行需輸入授權密碼（由開發者提供）

### 方式二：使用 Python 直接執行

```bash
# 安裝依賴
pip install -r requirements.txt

# 啟動桌面應用程式
python main_gui.py

# 或分開執行（僅監控）
python listener.py

# 或分開執行（僅網頁）
python app.py
```

---

## 授權驗證

程式中包含硬體指紋驗證機制，密碼由開發者提供。
首次執行後，授權資訊會寫入 `license.dat`（同目錄），
之後在同一台電腦無需再輸入密碼。
將程式複製到其他電腦需重新驗證。

---

## 網頁查詢

啟動後開啟瀏覽器造訪 `http://127.0.0.1:3333`

功能：
- 按日期檢視訊息
- 依發送者篩選
- 時間由新到舊 / 由舊到新排序

---

## Telegram Bot 設定

若要啟用 Telegram 轉發功能，請編輯 `.env` 檔案：

```
TG_BOT_TOKEN=你的_Token
TG_CHAT_ID=你的_Chat_ID
FLASK_PORT=3333
```

如何取得 Token 與 Chat ID：
1. 在 Telegram 搜尋 `@BotFather`，傳送 `/newbot` 申請 Bot
2. 將取得的 Token 填入 `TG_BOT_TOKEN`
3. 在 Telegram 搜尋 `@userinfobot`，傳送 `/start` 取得 Chat ID
4. 填入 `TG_CHAT_ID`

---

## 打包說明

```bash
# 在專案目錄下執行（需有 Python 環境）
build.bat
```

完成後交付 `dist\LINE_訊息備份系統\` 資料夾即可。

---

## 已知限制

- 僅支援純文字訊息（圖片、語音、貼圖、檔案無法備份）
- 自己發出的訊息不會被記錄（系統不會產生通知）
- 若對方傳送極長訊息，僅能備份通知顯示的前段文字
- LINE 官方同一帳號同一時間僅能在一台電腦登入

---

## 資料結構

```
SQLite 資料庫：line_backup.db
Table: messages
  - id          INTEGER PRIMARY KEY
  - timestamp   DATETIME  （訊息時間）
  - date_str    TEXT      （日期 YYYY-MM-DD）
  - sender      TEXT      （發送者名稱）
  - content     TEXT      （訊息內容）
  - created_at  DATETIME  （寫入時間）
```

---

## 授權

本軟體僅授權於合法用途，禁止未經授權的散佈與商業使用。
