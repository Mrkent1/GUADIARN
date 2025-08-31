# AntiFakeXML P1 - Package Project
# Đóng gói toàn bộ source code + scripts test

Write-Host "🚀 ANTIFAKEXML P1 - PACKAGE PROJECT" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Green

# Tạo thư mục tạm
$tempDir = "temp_package"
if (Test-Path $tempDir) {
    Remove-Item $tempDir -Recurse -Force
}
New-Item -ItemType Directory -Path $tempDir | Out-Null

Write-Host "📁 Tạo thư mục tạm: $tempDir" -ForegroundColor Cyan

# Copy các thư mục chính
$folders = @("src", "scripts", "templates", "config")
foreach ($folder in $folders) {
    if (Test-Path $folder) {
        Write-Host "📂 Copy thư mục: $folder" -ForegroundColor Blue
        Copy-Item $folder -Destination $tempDir -Recurse -Force
    }
}

# Copy các file Python test
$pythonFiles = @("test_full_system.py", "test_machine_simulation.py", "test_end_to_end.py", "run_all_tests.py")
foreach ($file in $pythonFiles) {
    if (Test-Path $file) {
        Write-Host "📄 Copy file: $file" -ForegroundColor Blue
        Copy-Item $file -Destination $tempDir -Force
    }
}

# Copy các file khác
$otherFiles = @("README.md", "AntiFakeXML.sln", "config.py", "build_msi.ps1", "create_installer.ps1")
foreach ($file in $otherFiles) {
    if (Test-Path $file) {
        Write-Host "📄 Copy file: $file" -ForegroundColor Blue
        Copy-Item $file -Destination $tempDir -Force
    }
}

# Copy các file PHASE
$phaseFiles = Get-ChildItem -Path . -Filter "PHASE_*.md"
foreach ($file in $phaseFiles) {
    Write-Host "📄 Copy file: $($file.Name)" -ForegroundColor Blue
    Copy-Item $file.FullName -Destination $tempDir -Force
}

# Tạo file README cho package
$readmeContent = @"
# AntiFakeXML P1 - Complete Project Package

## 📦 Nội dung package:

### 🔧 Source Code (.NET)
- **AntiFakeXML.Core** - Thư viện chính
- **AntiFakeXML.BotGuard.Service** - Service watchdog  
- **AntiFakeXML.SyncGuard.Service** - Service bảo vệ file
- **AntiFakeXML.XmlProxy** - Proxy xử lý XML
- **AntiFakeXML.Installer** - Installer project

### 🧪 Test Scripts (Python)
- **test_full_system.py** - Test toàn bộ hệ thống
- **test_machine_simulation.py** - Mô phỏng máy con
- **test_end_to_end.py** - Test end-to-end
- **run_all_tests.py** - Script tổng hợp test

### 🚀 PowerShell Scripts
- **scripts/** - Tất cả scripts PowerShell
- **build_msi.ps1** - Build MSI package
- **create_installer.ps1** - Tạo installer

### 📋 Configuration
- **config/** - Cấu hình dự án
- **templates/** - File XML mẫu
- **config.py** - Python config

### 📚 Documentation
- **README.md** - Hướng dẫn chính
- **PHASE_*.md** - Tài liệu từng giai đoạn

## 🎯 Cách sử dụng:

### 1. Build Project (.NET)
```bash
dotnet build AntiFakeXML.sln
```

### 2. Chạy Tests
```bash
python test_full_system.py          # Test toàn bộ hệ thống
python test_machine_simulation.py   # Test mô phỏng máy con
python test_end_to_end.py          # Test end-to-end
python run_all_tests.py            # Chạy tất cả tests
```

### 3. Build Installer
```bash
.\build_msi.ps1
.\create_installer.ps1
```

## 🔐 Yêu cầu hệ thống:
- .NET 9 SDK
- Python 3.8+
- PowerShell 5.1+
- WiX Toolset (cho MSI build)

## 📅 Ngày đóng gói: $(Get-Date -Format "yyyy-MM-dd HH:mm:ss")

---
**AntiFakeXML P1 - Hệ thống chống giả mạo XML thông minh** 🚀
"@

$readmeContent | Out-File -FilePath (Join-Path $tempDir "PACKAGE_README.md") -Encoding UTF8
Write-Host "📝 Tạo file README cho package" -ForegroundColor Cyan

# Tạo file ZIP
$outputFile = "AntiFakeXML_P1_Complete_Project.zip"
Write-Host "🗜️ Đang tạo file ZIP: $outputFile" -ForegroundColor Yellow

try {
    # Sử dụng PowerShell Compress-Archive
    Compress-Archive -Path "$tempDir\*" -DestinationPath $outputFile -Force
    
    Write-Host "✅ Đóng gói thành công!" -ForegroundColor Green
    
    # Hiển thị thông tin file
    $fileInfo = Get-Item $outputFile
    $sizeMB = [math]::Round($fileInfo.Length / 1MB, 2)
    Write-Host "📦 File package: $outputFile" -ForegroundColor Green
    Write-Host "📊 Kích thước: $sizeMB MB" -ForegroundColor Cyan
    Write-Host "📅 Thời gian tạo: $($fileInfo.CreationTime)" -ForegroundColor Cyan
    
} catch {
    Write-Host "❌ Lỗi khi tạo ZIP: $($_.Exception.Message)" -ForegroundColor Red
}

# Dọn dẹp thư mục tạm
Write-Host "🧹 Dọn dẹp thư mục tạm..." -ForegroundColor Yellow
if (Test-Path $tempDir) {
    Remove-Item $tempDir -Recurse -Force
}

Write-Host "============================================================" -ForegroundColor Green
Write-Host "🎉 HOÀN THÀNH ĐÓNG GÓI PROJECT!" -ForegroundColor Green
Write-Host "📦 File: $outputFile" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Green
