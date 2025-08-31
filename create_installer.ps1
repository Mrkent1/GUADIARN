# AntiFakeXML P1 - Installer Package Creator
Write-Host "=== AntiFakeXML P1 - Installer Package Creator ===" -ForegroundColor Green

# Create installer directory
$installerDir = "installer"
if (Test-Path $installerDir) {
    Remove-Item $installerDir -Recurse -Force
}
New-Item -ItemType Directory -Force -Path $installerDir | Out-Null

# Create subdirectories
$subDirs = @("bin", "config", "syncthing", "scripts", "logs", "SyncFolder")
foreach ($dir in $subDirs) {
    New-Item -ItemType Directory -Force -Path "$installerDir\$dir" | Out-Null
}

Write-Host "✓ Installer directory created" -ForegroundColor Green

# Copy files from publish
Write-Host "Copying files from publish..." -ForegroundColor Cyan
Copy-Item "publish\*.exe" "$installerDir\bin\" -Force
Copy-Item "publish\*.dll" "$installerDir\bin\" -Force
Copy-Item "publish\*.json" "$installerDir\bin\" -Force
Write-Host "✓ Files copied from publish" -ForegroundColor Green

# Copy config files
Write-Host "Copying config files..." -ForegroundColor Cyan
Copy-Item "config\*" "$installerDir\config\" -Force
Write-Host "✓ Config files copied" -ForegroundColor Green

# Copy scripts
Write-Host "Copying PowerShell scripts..." -ForegroundColor Cyan
Copy-Item "scripts\*.ps1" "$installerDir\scripts\" -Force
Write-Host "✓ Scripts copied" -ForegroundColor Green

# Create auto-install script
$installScript = @"
# AntiFakeXML P1 - Auto Install Script
Write-Host "=== AntiFakeXML P1 - Auto Install ===" -ForegroundColor Green

# Create installation directory
`$base = "C:\AntiFakeXML"
New-Item -ItemType Directory -Force -Path `$base,"`$base\logs","`$base\SyncFolder","`$base\config","`$base\bin","`$base\syncthing" | Out-Null

# Copy files
Copy-Item "bin\*" "`$base\bin" -Recurse -Force
Copy-Item "config\*" "`$base\config" -Recurse -Force
Copy-Item "scripts\*" "`$base\scripts" -Recurse -Force

# Install Windows Services
sc.exe create SyncGuard binPath= "`"`$base\bin\SyncGuard.exe`"" start= auto DisplayName= "SyncGuard"
sc.exe create BotGuard binPath= "`"`$base\bin\BotGuard.exe`"" start= auto DisplayName= "BotGuard"

Write-Host "✓ Installation completed!" -ForegroundColor Green
"@

$installScript | Out-File "$installerDir\install.ps1" -Encoding UTF8

# Create README file
$readmeContent = @"
# AntiFakeXML P1 - Installer Package

## Installation
1. Extract installer folder
2. Run PowerShell as Administrator
3. Run: .\install.ps1

## Structure
- bin\: Executables
- config\: Configuration
- scripts\: PowerShell scripts
- logs\: Log files
- SyncFolder\: Sync folder

---
*Auto generated*
"@

$readmeContent | Out-File "$installerDir\README.md" -Encoding UTF8

# Create ZIP file
$zipPath = "AntiFakeXML_P1_Installer.zip"
if (Test-Path $zipPath) {
    Remove-Item $zipPath -Force
}

Write-Host "Creating ZIP installer..." -ForegroundColor Cyan
Compress-Archive -Path "$installerDir\*" -DestinationPath $zipPath -Force

Write-Host "=== Completed! ===" -ForegroundColor Green
Write-Host "ZIP installer: $zipPath" -ForegroundColor Cyan
Write-Host "Installer directory: $installerDir\" -ForegroundColor Cyan
