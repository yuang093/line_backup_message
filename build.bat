@echo off
chcp 65001 >nul 2>&1
title LINE Backup - PyInstaller Builder

echo ========================================
echo  LINE Notification Monitor - Build Tool
echo ========================================
echo.

echo [1/4] Installing PyInstaller...
pip install pyinstaller -q
if errorlevel 1 (
    echo [FAIL] pip install failed. Check network.
    pause
    exit /b 1
)
echo [OK]

echo.
echo [2/4] Checking files...
if not exist "main_gui.py" (
    echo [FAIL] main_gui.py not found.
    pause
    exit /b 1
)
if not exist "templates" (
    echo [FAIL] templates folder not found.
    pause
    exit /b 1
)
echo [OK]

echo.
echo [3/4] Running PyInstaller (may take a few minutes)...
python -m PyInstaller main_gui.spec --clean
if errorlevel 1 (
    echo.
    echo [FAIL] PyInstaller error. Check output above.
    pause
    exit /b 1
)
echo [OK]

echo.
echo [4/4] Copying .env to output...
if exist "dist\LINE_Backup" (
    copy /y ".env" "dist\LINE_Backup\" >nul 2>&1
    if errorlevel 1 (
        echo [WARN] copy failed. Place .env next to LINE_Backup.exe manually.
    ) else (
        echo [OK] .env copied to dist\LINE_Backup\
    )
) else (
    copy /y ".env" "dist\" >nul 2>&1
    if errorlevel 1 (
        echo [WARN] copy failed. Place .env next to LINE_Backup.exe manually.
    ) else (
        echo [OK] .env copied to dist\
    )
)

echo.
echo ========================================
echo  Build complete!
echo ========================================
echo.
if exist "dist\LINE_Backup\LINE_Backup.exe" (
    echo  exe: dist\LINE_Backup\LINE_Backup.exe
    echo  Place .env next to the exe.
) else if exist "dist\LINE_Backup.exe" (
    echo  exe: dist\LINE_Backup.exe ^(standalone^)
    echo  Place .env next to the exe.
) else (
    echo  exe: not found in dist\
)
echo.
echo  Run: double-click the exe to start.
pause
