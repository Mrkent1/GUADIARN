# AntiFakeXML P1 - Auto Startup PowerShell Script
# Chạy tự động khi file exe được đồng bộ từ Syncthing

Write-Host "=== AntiFakeXML P1 - Auto Startup ===" -ForegroundColor Green
Write-Host "Starting at: $(Get-Date)" -ForegroundColor Cyan

# Kiểm tra quyền Administrator
if (-NOT ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole] "Administrator")) {
    Write-Error "This script requires Administrator privileges!"
    Write-Host "Please run PowerShell as Administrator and try again." -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Kiểm tra thư mục cài đặt
$baseDir = "C:\AntiFakeXML"
if (-not (Test-Path $baseDir)) {
    Write-Error "AntiFakeXML not installed at $baseDir"
    Write-Host "Please run installer first" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Kiểm tra file exe mới
$binDir = "$baseDir\bin"
$syncGuardExe = "$binDir\SyncGuard.exe"
$botGuardExe = "$binDir\BotGuard.exe"

if (-not (Test-Path $syncGuardExe)) {
    Write-Error "SyncGuard.exe not found at $syncGuardExe"
    Read-Host "Press Enter to exit"
    exit 1
}

if (-not (Test-Path $botGuardExe)) {
    Write-Error "BotGuard.exe not found at $botGuardExe"
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host "✓ Found executables, starting services..." -ForegroundColor Green

try {
    # Dừng services cũ nếu có
    Write-Host "Stopping old services..." -ForegroundColor Yellow
    Stop-Service "SyncGuard" -ErrorAction SilentlyContinue
    Stop-Service "BotGuard" -ErrorAction SilentlyContinue
    Start-Sleep -Seconds 3
    
    # Xóa services cũ nếu có
    Write-Host "Removing old services..." -ForegroundColor Yellow
    Remove-Service "SyncGuard" -ErrorAction SilentlyContinue
    Remove-Service "BotGuard" -ErrorAction SilentlyContinue
    
    # Tạo services mới
    Write-Host "Creating new services..." -ForegroundColor Yellow
    sc.exe create SyncGuard binPath= "`"$syncGuardExe`"" start= auto DisplayName= "SyncGuard"
    sc.exe create BotGuard binPath= "`"$botGuardExe`"" start= auto DisplayName= "BotGuard"
    
    # Khởi động services
    Write-Host "Starting services..." -ForegroundColor Yellow
    Start-Service SyncGuard
    Start-Service BotGuard
    
    # Kiểm tra trạng thái
    Write-Host "Checking service status..." -ForegroundColor Cyan
    $syncGuardStatus = Get-Service "SyncGuard"
    $botGuardStatus = Get-Service "BotGuard"
    
    Write-Host "SyncGuard Status: $($syncGuardStatus.Status)" -ForegroundColor $(if ($syncGuardStatus.Status -eq "Running") { "Green" } else { "Red" })
    Write-Host "BotGuard Status: $($botGuardStatus.Status)" -ForegroundColor $(if ($botGuardStatus.Status -eq "Running") { "Green" } else { "Red" })
    
    if ($syncGuardStatus.Status -eq "Running" -and $botGuardStatus.Status -eq "Running") {
        Write-Host "✓ All services started successfully!" -ForegroundColor Green
    } else {
        Write-Warning "Some services failed to start"
    }
}
catch {
    Write-Error "Error during startup: $_"
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host "=== Auto Startup Completed ===" -ForegroundColor Green
Write-Host "Services should be running now" -ForegroundColor Cyan
Read-Host "Press Enter to exit"
