# AntiFakeXML P1 - MSI Build Script
# Tạo file MSI installer hoàn chỉnh

Write-Host "=== AntiFakeXML P1 - MSI Build Script ===" -ForegroundColor Green
Write-Host "Bắt đầu build MSI package..." -ForegroundColor Yellow

# Kiểm tra .NET
if (-not (Get-Command "dotnet" -ErrorAction SilentlyContinue)) {
    Write-Error ".NET SDK không được cài đặt!"
    exit 1
}

# Kiểm tra thư mục publish
if (-not (Test-Path "publish")) {
    Write-Error "Thư mục publish không tồn tại! Hãy build dự án trước."
    exit 1
}

# Tạo thư mục installer
$installerDir = "installer"
if (Test-Path $installerDir) {
    Remove-Item $installerDir -Recurse -Force
}
New-Item -ItemType Directory -Force -Path $installerDir | Out-Null

# Copy Syncthing portable
$syncthingDir = "installer\syncthing"
New-Item -ItemType Directory -Force -Path $syncthingDir | Out-Null

# Tải Syncthing portable nếu chưa có
$syncthingExe = "installer\syncthing\syncthing.exe"
if (-not (Test-Path $syncthingExe)) {
    Write-Host "Tải Syncthing portable..." -ForegroundColor Cyan
    $syncthingUrl = "https://github.com/syncthing/syncthing/releases/latest/download/syncthing-windows-amd64.zip"
    $syncthingZip = "installer\syncthing.zip"
    
    try {
        Invoke-WebRequest -Uri $syncthingUrl -OutFile $syncthingZip
        Expand-Archive -Path $syncthingZip -DestinationPath "installer\syncthing_temp" -Force
        Copy-Item "installer\syncthing_temp\syncthing.exe" $syncthingExe -Force
        Remove-Item "installer\syncthing_temp" -Recurse -Force
        Remove-Item $syncthingZip -Force
        Write-Host "✓ Syncthing portable đã tải thành công" -ForegroundColor Green
    }
    catch {
        Write-Warning "Không thể tải Syncthing, sử dụng file có sẵn nếu có..."
    }
}

# Tạo icon đơn giản
$iconPath = "installer\icon.ico"
if (-not (Test-Path $iconPath)) {
    Write-Host "Tạo icon mặc định..." -ForegroundColor Cyan
    # Tạo file icon đơn giản (placeholder)
    Copy-Item "src\AntiFakeXML.Core\bin\Debug\net9.0\AntiFakeXML.Core.dll" $iconPath -Force
}

# Build WiX project
Write-Host "Build WiX installer..." -ForegroundColor Cyan
try {
    Push-Location "src\AntiFakeXML.Installer"
    
    # Restore packages
    dotnet restore
    
    # Build project
    dotnet build --configuration Release
    
    # Build MSI
    dotnet run --configuration Release
    
    # Copy MSI ra thư mục gốc
    $msiFile = Get-ChildItem -Path "bin\Release" -Filter "*.msi" | Select-Object -First 1
    if ($msiFile) {
        Copy-Item $msiFile.FullName "..\..\installer\AntiFakeXML_P1.msi" -Force
        Write-Host "✓ MSI package đã tạo thành công: installer\AntiFakeXML_P1.msi" -ForegroundColor Green
    } else {
        Write-Error "Không tìm thấy file MSI sau khi build!"
    }
    
    Pop-Location
}
catch {
    Write-Error "Lỗi khi build WiX installer: $_"
    Pop-Location
    exit 1
}

# Tạo file README cho installer
$readmeContent = @"
# AntiFakeXML P1 - MSI Installer

## 📦 Thông tin Package
- **Tên**: AntiFakeXML P1
- **Phiên bản**: 1.0.0.0
- **Nhà phát triển**: AntiFakeXML Team
- **Mô tả**: Hệ thống bảo vệ file XML tờ khai thuế

## 🚀 Cài đặt
1. **Chạy file MSI**: Double-click `AntiFakeXML_P1.msi`
2. **Làm theo hướng dẫn**: Chọn thư mục cài đặt
3. **Hoàn tất**: Hệ thống sẽ tự động cài đặt services

## 📁 Cấu trúc cài đặt
```
C:\AntiFakeXML\
├── bin\                    # Executables
│   ├── SyncGuard.exe      # Service bảo vệ XML
│   ├── BotGuard.exe       # Service watchdog
│   └── XmlProxy.exe       # Hook mở file XML
├── config\                 # Cấu hình
│   ├── app_config.env     # Cấu hình ứng dụng
│   ├── telegram_config.env # Cấu hình Telegram Bot
│   └── manifest.json      # Danh sách file XML gốc
├── syncthing\             # Syncthing portable
│   └── syncthing.exe      # Client đồng bộ
├── scripts\               # PowerShell scripts
│   └── install_services.ps1
├── logs\                  # Log files
└── SyncFolder\            # Kho đồng bộ
```

## ⚙️ Services tự động
- **SyncGuard**: Bảo vệ file XML real-time
- **BotGuard**: Watchdog hệ thống
- **Syncthing**: Đồng bộ file qua mạng

## 🔧 Cấu hình sau cài đặt
1. **Telegram Bot**: Cập nhật token và chat ID
2. **Syncthing**: Cấu hình thiết bị đồng bộ
3. **Manifest**: Thêm file XML cần bảo vệ

## 📞 Hỗ trợ
- **Documentation**: Xem README.md chính
- **Issues**: Báo cáo vấn đề qua Telegram Bot
- **Updates**: Kiểm tra phiên bản mới

---
*Được tạo tự động bởi build script*
"@

$readmeContent | Out-File -FilePath "installer\README.md" -Encoding UTF8

Write-Host "=== Build hoàn tất! ===" -ForegroundColor Green
Write-Host "MSI package: installer\AntiFakeXML_P1.msi" -ForegroundColor Cyan
Write-Host "README: installer\README.md" -ForegroundColor Cyan
Write-Host "Thư mục installer: installer\" -ForegroundColor Cyan
