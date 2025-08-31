# AntiFakeXML P1 - Create Project Package
# Đóng gói toàn bộ source code + scripts test thành file ZIP

param(
    [string]$OutputPath = "AntiFakeXML_P1_Complete_Project.zip"
)

Write-Host "🚀 ANTIFAKEXML P1 - CREATE PROJECT PACKAGE" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Green
Write-Host "Đang đóng gói toàn bộ project..." -ForegroundColor Yellow

# Tạo thư mục tạm để đóng gói
$tempDir = "temp_package"
if (Test-Path $tempDir) {
    Remove-Item $tempDir -Recurse -Force
}
New-Item -ItemType Directory -Path $tempDir | Out-Null

Write-Host "📁 Tạo thư mục tạm: $tempDir" -ForegroundColor Cyan

# Danh sách các thư mục và file cần đóng gói
$includeItems = @(
    # Source code chính
    "src",
    
    # Scripts test
    "test_full_system.py",
    "test_machine_simulation.py", 
    "test_end_to_end.py",
    "run_all_tests.py",
    "create_project_package.ps1",
    
    # Scripts PowerShell
    "scripts",
    
    # Templates
    "templates",
    
    # Config files
    "config",
    
    # Documentation
    "README.md",
    "PHASE_1_MSI_PACKAGE.md",
    "PHASE_2_AUTO_STARTUP.md", 
    "PHASE_3_DELETE_COMMANDS.md",
    
    # Project files
    "AntiFakeXML.sln",
    "config.py",
    
    # Build scripts
    "build_msi.ps1",
    "create_installer.ps1"
)

# Copy các thư mục và file
foreach ($item in $includeItems) {
    if (Test-Path $item) {
        $destPath = Join-Path $tempDir $item
        if (Test-Path $item -PathType Container) {
            # Copy thư mục
            Write-Host "📂 Copy thư mục: $item" -ForegroundColor Blue
            Copy-Item $item -Destination $tempDir -Recurse -Force
        } else {
            # Copy file
            Write-Host "📄 Copy file: $item" -ForegroundColor Blue
            Copy-Item $item -Destination $tempDir -Force
        }
    } else {
        Write-Host "⚠️ Không tìm thấy: $item" -ForegroundColor Yellow
    }
}

# Tạo file README cho package
$packageReadme = @"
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

$packageReadme | Out-File -FilePath (Join-Path $tempDir "PACKAGE_README.md") -Encoding UTF8

Write-Host "📝 Tạo file README cho package" -ForegroundColor Cyan

# Tạo file manifest
$manifest = @{
    PackageName = "AntiFakeXML_P1_Complete_Project"
    Version = "1.0.0"
    CreatedDate = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    Description = "Complete AntiFakeXML P1 project with source code and test scripts"
    Components = @{
        SourceCode = "src/"
        TestScripts = @("test_*.py", "run_all_tests.py")
        PowerShellScripts = "scripts/"
        Configuration = "config/"
        Templates = "templates/"
        Documentation = @("README.md", "PHASE_*.md")
        BuildScripts = @("build_msi.ps1", "create_installer.ps1")
    }
    Requirements = @{
        DotNet = "9.0+"
        Python = "3.8+"
        PowerShell = "5.1+"
        WiXToolset = "3.11+"
    }
}

$manifest | ConvertTo-Json -Depth 10 | Out-File -FilePath (Join-Path $tempDir "package_manifest.json") -Encoding UTF8

Write-Host "📋 Tạo file manifest" -ForegroundColor Cyan

# Tạo file ZIP
Write-Host "🗜️ Đang tạo file ZIP..." -ForegroundColor Yellow

try {
    # Sử dụng .NET để tạo ZIP (không cần 7-Zip)
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    
    if (Test-Path $OutputPath) {
        Remove-Item $OutputPath -Force
    }
    
    [System.IO.Compression.ZipFile]::CreateFromDirectory($tempDir, $OutputPath)
    
    Write-Host "✅ Đóng gói thành công!" -ForegroundColor Green
    Write-Host "📦 File package: $OutputPath" -ForegroundColor Green
    
    # Hiển thị thông tin file
    $fileInfo = Get-Item $OutputPath
    $sizeMB = [math]::Round($fileInfo.Length / 1MB, 2)
    Write-Host "📊 Kích thước: $sizeMB MB" -ForegroundColor Cyan
    Write-Host "📅 Thời gian tạo: $($fileInfo.CreationTime)" -ForegroundColor Cyan
    
} catch {
    Write-Host "❌ Lỗi khi tạo ZIP: $($_.Exception.Message)" -ForegroundColor Red
    
    # Fallback: Sử dụng PowerShell Compress-Archive
    Write-Host "🔄 Thử sử dụng PowerShell Compress-Archive..." -ForegroundColor Yellow
    
    try {
        Compress-Archive -Path "$tempDir\*" -DestinationPath $OutputPath -Force
        Write-Host "✅ Đóng gói thành công với PowerShell!" -ForegroundColor Green
    } catch {
        Write-Host "❌ Lỗi cả hai phương pháp!" -ForegroundColor Red
        Write-Host "💡 Vui lòng cài đặt 7-Zip hoặc kiểm tra quyền truy cập" -ForegroundColor Yellow
    }
}

# Dọn dẹp thư mục tạm
Write-Host "🧹 Dọn dẹp thư mục tạm..." -ForegroundColor Yellow
if (Test-Path $tempDir) {
    Remove-Item $tempDir -Recurse -Force
}

Write-Host "============================================================" -ForegroundColor Green
Write-Host "🎉 HOÀN THÀNH ĐÓNG GÓI PROJECT!" -ForegroundColor Green
Write-Host "📦 File: $OutputPath" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Green
