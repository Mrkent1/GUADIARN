# AntiFakeXML P1 - Simple Package Script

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

# Tạo file README đơn giản
$readmeContent = "AntiFakeXML P1 - Complete Project Package`n`nSource Code + Test Scripts + Documentation`nCreated: $(Get-Date)"
$readmeContent | Out-File -FilePath (Join-Path $tempDir "PACKAGE_README.txt") -Encoding UTF8

Write-Host "📝 Tạo file README cho package" -ForegroundColor Cyan

# Tạo file ZIP
$outputFile = "AntiFakeXML_P1_Complete_Project.zip"
Write-Host "🗜️ Đang tạo file ZIP: $outputFile" -ForegroundColor Yellow

try {
    Compress-Archive -Path "$tempDir\*" -DestinationPath $outputFile -Force
    Write-Host "✅ Đóng gói thành công!" -ForegroundColor Green
    
    $fileInfo = Get-Item $outputFile
    $sizeMB = [math]::Round($fileInfo.Length / 1MB, 2)
    Write-Host "📦 File package: $outputFile" -ForegroundColor Green
    Write-Host "📊 Kích thước: $sizeMB MB" -ForegroundColor Cyan
    Write-Host "📅 Thời gian tạo: $($fileInfo.CreationTime)" -ForegroundColor Cyan
    
} catch {
    Write-Host "❌ Lỗi khi tạo ZIP: $($_.Exception.Message)" -ForegroundColor Red
}

# Dọn dẹp
Write-Host "🧹 Dọn dẹp thư mục tạm..." -ForegroundColor Yellow
if (Test-Path $tempDir) {
    Remove-Item $tempDir -Recurse -Force
}

Write-Host "============================================================" -ForegroundColor Green
Write-Host "🎉 HOÀN THÀNH ĐÓNG GÓI PROJECT!" -ForegroundColor Green
Write-Host "📦 File: $outputFile" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Green
