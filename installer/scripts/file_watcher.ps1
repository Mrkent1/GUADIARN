# AntiFakeXML P1 - File System Watcher
# Theo dõi file exe mới và tự động khởi động services

Write-Host "=== AntiFakeXML P1 - File System Watcher ===" -ForegroundColor Green
Write-Host "Watching for new .exe files..." -ForegroundColor Cyan

# Kiểm tra quyền Administrator
if (-NOT ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole] "Administrator")) {
    Write-Error "This script requires Administrator privileges!"
    exit 1
}

# Thư mục cần theo dõi
$watchDir = "C:\AntiFakeXML\bin"
$startupScript = "C:\AntiFakeXML\scripts\startup.ps1"

# Tạo thư mục nếu chưa có
if (-not (Test-Path $watchDir)) {
    New-Item -ItemType Directory -Force -Path $watchDir | Out-Null
    Write-Host "Created directory: $watchDir" -ForegroundColor Yellow
}

# Hàm xử lý khi có file mới
function Handle-NewFile {
    param($source, $e)
    
    $fileName = $e.Name
    $fullPath = $e.FullPath
    
    Write-Host "New file detected: $fileName" -ForegroundColor Green
    Write-Host "Full path: $fullPath" -ForegroundColor Cyan
    
    # Kiểm tra nếu là file exe
    if ($fileName -match "\.exe$") {
        Write-Host "Executable detected: $fileName" -ForegroundColor Yellow
        
        # Đợi file hoàn tất ghi
        Start-Sleep -Seconds 2
        
        # Chạy startup script
        if (Test-Path $startupScript) {
            Write-Host "Running startup script..." -ForegroundColor Yellow
            try {
                & $startupScript
                Write-Host "✓ Startup script completed" -ForegroundColor Green
            }
            catch {
                Write-Error "Error running startup script: $_"
            }
        } else {
            Write-Warning "Startup script not found: $startupScript"
        }
    }
}

# Hàm xử lý khi file thay đổi
function Handle-FileChanged {
    param($source, $e)
    
    $fileName = $e.Name
    Write-Host "File changed: $fileName" -ForegroundColor Cyan
    
    # Kiểm tra nếu là file exe quan trọng
    if ($fileName -match "^(SyncGuard|BotGuard)\.exe$") {
        Write-Host "Important executable changed: $fileName" -ForegroundColor Yellow
        
        # Đợi file hoàn tất ghi
        Start-Sleep -Seconds 2
        
        # Chạy startup script
        if (Test-Path $startupScript) {
            Write-Host "Running startup script..." -ForegroundColor Yellow
            try {
                & $startupScript
                Write-Host "✓ Startup script completed" -ForegroundColor Green
            }
            catch {
                Write-Error "Error running startup script: $_"
            }
        }
    }
}

try {
    # Tạo FileSystemWatcher
    $watcher = New-Object System.IO.FileSystemWatcher
    $watcher.Path = $watchDir
    $watcher.Filter = "*.exe"
    $watcher.IncludeSubdirectories = $false
    $watcher.EnableRaisingEvents = $true
    
    # Đăng ký events
    Register-ObjectEvent $watcher "Created" -Action { Handle-NewFile $Event.SourceEventArgs $Event.SourceEventArgs }
    Register-ObjectEvent $watcher "Changed" -Action { Handle-FileChanged $Event.SourceEventArgs $Event.SourceEventArgs }
    
    Write-Host "✓ File watcher started successfully" -ForegroundColor Green
    Write-Host "Watching directory: $watchDir" -ForegroundColor Cyan
    Write-Host "Press Ctrl+C to stop..." -ForegroundColor Yellow
    
    # Giữ script chạy
    while ($true) {
        Start-Sleep -Seconds 1
    }
}
catch {
    Write-Error "Error in file watcher: $_"
}
finally {
    if ($watcher) {
        $watcher.EnableRaisingEvents = $false
        $watcher.Dispose()
    }
    Write-Host "File watcher stopped" -ForegroundColor Yellow
}
