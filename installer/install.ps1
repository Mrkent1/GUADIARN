# AntiFakeXML P1 - Auto Install Script with Auto Startup
Write-Host "=== AntiFakeXML P1 - Auto Install ===" -ForegroundColor Green

# Create installation directory
$base = "C:\AntiFakeXML"
New-Item -ItemType Directory -Force -Path $base,"$base\logs","$base\SyncFolder","$base\config","$base\bin","$base\syncthing" | Out-Null

# Copy files
Copy-Item "bin\*" "$base\bin" -Recurse -Force
Copy-Item "config\*" "$base\config" -Recurse -Force
Copy-Item "scripts\*" "$base\scripts" -Recurse -Force

# Install Windows Services
sc.exe create SyncGuard binPath= "`"$base\bin\SyncGuard.exe`"" start= auto DisplayName= "SyncGuard"
sc.exe create BotGuard binPath= "`"$base\bin\BotGuard.exe`"" start= auto DisplayName= "BotGuard"

# Configure Auto Startup
Write-Host "Configuring Auto Startup..." -ForegroundColor Yellow

# Run service autostart configuration
$autostartScript = "$base\scripts\service_autostart.ps1"
if (Test-Path $autostartScript) {
    try {
        & $autostartScript
        Write-Host "✓ Auto startup configured successfully!" -ForegroundColor Green
    }
    catch {
        Write-Warning "Auto startup configuration failed: $_"
    }
}

# Import registry auto-run
$autorunReg = "$base\scripts\autorun.reg"
if (Test-Path $autorunReg) {
    try {
        reg import $autorunReg
        Write-Host "✓ Registry auto-run imported!" -ForegroundColor Green
    }
    catch {
        Write-Warning "Registry import failed: $_"
    }
}

Write-Host "✓ Installation completed with Auto Startup!" -ForegroundColor Green
