# AntiFakeXML P1 - Basic Package Script

Write-Host "AntiFakeXML P1 - PACKAGE PROJECT" -ForegroundColor Green

# Tao thu muc tam
$tempDir = "temp_package"
if (Test-Path $tempDir) {
    Remove-Item $tempDir -Recurse -Force
}
New-Item -ItemType Directory -Path $tempDir | Out-Null

Write-Host "Tao thu muc tam: $tempDir" -ForegroundColor Cyan

# Copy cac thu muc chinh
$folders = @("src", "scripts", "templates", "config")
foreach ($folder in $folders) {
    if (Test-Path $folder) {
        Write-Host "Copy thu muc: $folder" -ForegroundColor Blue
        Copy-Item $folder -Destination $tempDir -Recurse -Force
    }
}

# Copy cac file Python test
$pythonFiles = @("test_full_system.py", "test_machine_simulation.py", "test_end_to_end.py", "run_all_tests.py")
foreach ($file in $pythonFiles) {
    if (Test-Path $file) {
        Write-Host "Copy file: $file" -ForegroundColor Blue
        Copy-Item $file -Destination $tempDir -Force
    }
}

# Copy cac file khac
$otherFiles = @("README.md", "AntiFakeXML.sln", "config.py", "build_msi.ps1", "create_installer.ps1")
foreach ($file in $otherFiles) {
    if (Test-Path $file) {
        Write-Host "Copy file: $file" -ForegroundColor Blue
        Copy-Item $file -Destination $tempDir -Force
    }
}

# Copy cac file PHASE
$phaseFiles = Get-ChildItem -Path . -Filter "PHASE_*.md"
foreach ($file in $phaseFiles) {
    Write-Host "Copy file: $($file.Name)" -ForegroundColor Blue
    Copy-Item $file.FullName -Destination $tempDir -Force
}

# Tao file README don gian
$readmeContent = "AntiFakeXML P1 - Complete Project Package`n`nSource Code + Test Scripts + Documentation`nCreated: $(Get-Date)"
$readmeContent | Out-File -FilePath (Join-Path $tempDir "PACKAGE_README.txt") -Encoding UTF8

Write-Host "Tao file README cho package" -ForegroundColor Cyan

# Tao file ZIP
$outputFile = "AntiFakeXML_P1_Complete_Project.zip"
Write-Host "Dang tao file ZIP: $outputFile" -ForegroundColor Yellow

try {
    Compress-Archive -Path "$tempDir\*" -DestinationPath $outputFile -Force
    Write-Host "Dong goi thanh cong!" -ForegroundColor Green
    
    $fileInfo = Get-Item $outputFile
    $sizeMB = [math]::Round($fileInfo.Length / 1MB, 2)
    Write-Host "File package: $outputFile" -ForegroundColor Green
    Write-Host "Kich thuoc: $sizeMB MB" -ForegroundColor Cyan
    Write-Host "Thoi gian tao: $($fileInfo.CreationTime)" -ForegroundColor Cyan
    
} catch {
    Write-Host "Loi khi tao ZIP: $($_.Exception.Message)" -ForegroundColor Red
}

# Don dep
Write-Host "Don dep thu muc tam..." -ForegroundColor Yellow
if (Test-Path $tempDir) {
    Remove-Item $tempDir -Recurse -Force
}

Write-Host "HOAN THANH DONG GOI PROJECT!" -ForegroundColor Green
Write-Host "File: $outputFile" -ForegroundColor Green
