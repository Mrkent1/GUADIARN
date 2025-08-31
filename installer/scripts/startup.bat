@echo off
REM AntiFakeXML P1 - Auto Startup Script
REM Chạy tự động khi file exe được đồng bộ từ Syncthing

echo === AntiFakeXML P1 - Auto Startup ===
echo Starting at: %date% %time%

REM Kiểm tra thư mục cài đặt
set BASE_DIR=C:\AntiFakeXML
if not exist "%BASE_DIR%" (
    echo Error: AntiFakeXML not installed at %BASE_DIR%
    echo Please run installer first
    pause
    exit /b 1
)

REM Kiểm tra file exe mới
set BIN_DIR=%BASE_DIR%\bin
if not exist "%BIN_DIR%\SyncGuard.exe" (
    echo Error: SyncGuard.exe not found
    pause
    exit /b 1
)

if not exist "%BIN_DIR%\BotGuard.exe" (
    echo Error: BotGuard.exe not found
    pause
    exit /b 1
)

echo Found executables, starting services...

REM Dừng services cũ nếu có
echo Stopping old services...
sc stop SyncGuard >nul 2>&1
sc stop BotGuard >nul 2>&1
timeout /t 3 /nobreak >nul

REM Xóa services cũ nếu có
echo Removing old services...
sc delete SyncGuard >nul 2>&1
sc delete BotGuard >nul 2>&1

REM Tạo services mới
echo Creating new services...
sc create SyncGuard binPath= "\"%BIN_DIR%\SyncGuard.exe\"" start= auto DisplayName= "SyncGuard"
sc create BotGuard binPath= "\"%BIN_DIR%\BotGuard.exe\"" start= auto DisplayName= "BotGuard"

REM Khởi động services
echo Starting services...
sc start SyncGuard
sc start BotGuard

REM Kiểm tra trạng thái
echo Checking service status...
sc query SyncGuard
sc query BotGuard

echo === Auto Startup Completed ===
echo Services should be running now
pause
