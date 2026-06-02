@echo off
chcp 65001 >nul 2>&1
title LINE 訊息備份系統 - 打包工具

echo ========================================
echo  LINE 訊息備份系統 - PyInstaller 打包
echo ========================================
echo.

echo [1/4] 安裝依賴...
pip install pyinstaller -q
if errorlevel 1 (
    echo [失敗] pyinstaller 安裝失敗，請確認網路連線
    pause
    exit /b 1
)
echo [完成]

echo.
echo [2/4] 確認必要檔案...
if not exist "main_gui.py" (
    echo [錯誤] 找不到 main_gui.py，請確認執行環境
    pause
    exit /b 1
)
if not exist "templates" (
    echo [錯誤] 找不到 templates 資料夾
    pause
    exit /b 1
)
if not exist ".env" (
    echo [錯誤] 找不到 .env 設定檔
    pause
    exit /b 1
)
echo [完成]

echo.
echo [3/4] 執行 PyInstaller 打包（可能需要幾分鐘）...
python -m PyInstaller main_gui.spec --clean
if errorlevel 1 (
    echo.
    echo [失敗] 打包過程發生錯誤，請查看上方訊息
    pause
    exit /b 1
)
echo [完成]

echo.
echo [4/4] 複製 .env 到輸出資料夾...
if exist "dist\LINE_訊息備份系統\.env" (
    echo .env 已在輸出目錄中
) else (
    copy /y ".env" "dist\LINE_訊息備份系統\"
    if errorlevel 1 (
        echo [警告] .env 複製失敗，請手動複製
    ) else (
        echo [完成]
    )
)

echo.
echo ========================================
echo  打包完成！
echo ========================================
echo.
echo  exe 位置：dist\LINE_訊息備份系統\LINE_訊息備份系統.exe
echo  執行方式：雙擊 LINE_訊息備份系統.exe 即可啟動
echo.
echo  建議將整個資料夾壓縮後交付客戶
echo.
pause
