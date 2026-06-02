# Database Schema

使用 SQLite3，資料庫檔案命名為 `line_backup.db`。

## Table: `messages`
記錄所有攔截到的 LINE 訊息。

| 欄位名稱 (Column) | 資料型態 (Type) | 說明 (Description) |
| :--- | :--- | :--- |
| `id` | INTEGER | Primary Key, Auto Increment |
| `timestamp` | DATETIME | 訊息攔截的完整時間戳記 (YYYY-MM-DD HH:MM:SS) |
| `date_str` | TEXT | 僅記錄日期 (YYYY-MM-DD)，用於網頁端快速分頁與篩選 |
| `sender` | TEXT | 發送者名稱 (從通知標題擷取) |
| `content` | TEXT | 訊息完整內容 (從通知內文擷取) |
| `created_at` | DATETIME | 系統寫入 DB 的時間 (通常同 timestamp，作為稽核用) |

## Indexing
- 建立 `idx_date` 於 `date_str` 欄位，加速網頁依日期查詢。
- 建立 `idx_sender` 於 `sender` 欄位，加速依聯絡人篩選。