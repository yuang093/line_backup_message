' LINE 訊息備份系統 - 開機自動執行腳本（背景執行）
' 下載後請將路徑改為實際 exe 位置
Set WshShell = CreateObject("WScript.Shell")
WshShell.Run Chr(34) & "LINE_訊息備份系統.exe" & Chr(34), 0
Set WshShell = Nothing
