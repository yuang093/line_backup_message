# 部署與備份指南

## 1. 打包 exe（使用 build.bat）

### 前置需求
1. 已安裝 Python 3.10+
2. 已執行 `pip install -r requirements.txt`
3. 已確認 `.env` 設定無誤（TG_BOT_TOKEN / TG_CHAT_ID）

### 打包步驟
1. 開啟命令列，切換至專案資料夾：
   ```
   cd C:\line
   ```
2. 執行打包腳本：
   ```
   build.bat
   ```
3. 等待 PyInstaller 完成（約 3~5 分鐘）
4. 結束後，`dist\LINE_訊息備份系統\` 即為交付資料夾

### 交付客戶
將 `dist\LINE_訊息備份系統\` 資料夾壓縮，並包含以下檔案：
- `LINE_訊息備份系統.exe` — 主程式
- `*.dll`、`*.pyd` — 執行所需的動態連結程式庫
- `.env` — 客戶的設定檔（需在交付前確認已填入正確數值）

> ⚠️ 交付前請再次確認 `.env` 中的 `TG_BOT_TOKEN` 與 `TG_CHAT_ID` 已填寫正確，且 `FLASK_PORT=3333` 已設定。

---

## 2. 開機背景自動執行（Windows）

使用 `start_monitor.vbs` 讓系統在背景自動啟動。

### 建立方式
在專案目錄建立 `start_monitor.vbs`，內容如下：

```vbscript
Set WshShell = CreateObject("WScript.Shell")
WshShell.Run Chr(34) & "C:\path\to\LINE_訊息備份系統\LINE_訊息備份系統.exe" & Chr(34), 0
Set WshShell = Nothing
```

### 設定開機自動執行
1. 按 `Win + R`，輸入 `shell:startup` 並執行
2. 將 `start_monitor.vbs` 捷徑複製進開機資料夾

### 移除開機自動執行
刪除開機資料夾中的捷徑即可。
