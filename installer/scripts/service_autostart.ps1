# AntiFakeXML P1 - Service Auto Startup Configuration
# Cấu hình services tự động khởi động

Write-Host "=== AntiFakeXML P1 - Service Auto Startup Configuration ===" -ForegroundColor Green

# Kiểm tra quyền Administrator
if (-NOT ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole] "Administrator")) {
    Write-Error "This script requires Administrator privileges!"
    Write-Host "Please run PowerShell as Administrator and try again." -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

try {
    # Cấu hình SyncGuard service
    Write-Host "Configuring SyncGuard service..." -ForegroundColor Yellow
    
    # Kiểm tra service có tồn tại không
    $syncGuardService = Get-Service "SyncGuard" -ErrorAction SilentlyContinue
    if ($syncGuardService) {
        # Cấu hình startup type
        Set-Service -Name "SyncGuard" -StartupType Automatic
        Write-Host "✓ SyncGuard startup type set to Automatic" -ForegroundColor Green
        
        # Cấu hình recovery options
        sc.exe failure SyncGuard reset= 86400 actions= restart/60000/restart/60000/restart/60000
        Write-Host "✓ SyncGuard recovery options configured" -ForegroundColor Green
    } else {
        Write-Warning "SyncGuard service not found"
    }
    
    # Cấu hình BotGuard service
    Write-Host "Configuring BotGuard service..." -ForegroundColor Yellow
    
    $botGuardService = Get-Service "BotGuard" -ErrorAction SilentlyContinue
    if ($botGuardService) {
        # Cấu hình startup type
        Set-Service -Name "BotGuard" -StartupType Automatic
        Write-Host "✓ BotGuard startup type set to Automatic" -ForegroundColor Green
        
        # Cấu hình recovery options
        sc.exe failure BotGuard reset= 86400 actions= restart/60000/restart/60000/restart/60000
        Write-Host "✓ BotGuard recovery options configured" -ForegroundColor Green
    } else {
        Write-Warning "BotGuard service not found"
    }
    
    # Cấu hình dependency chain
    Write-Host "Configuring service dependencies..." -ForegroundColor Yellow
    
    # BotGuard phụ thuộc vào SyncGuard
    if ($syncGuardService -and $botGuardService) {
        sc.exe config BotGuard depend= SyncGuard
        Write-Host "✓ BotGuard depends on SyncGuard" -ForegroundColor Green
    }
    
    # Cấu hình registry auto-run
    Write-Host "Configuring registry auto-run..." -ForegroundColor Yellow
    
    $startupScript = "C:\AntiFakeXML\scripts\startup.ps1"
    $startupCommand = "powershell.exe -ExecutionPolicy Bypass -File `"$startupScript`""
    
    # HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Run
    $userRunKey = "HKCU:\Software\Microsoft\Windows\CurrentVersion\Run"
    Set-ItemProperty -Path $userRunKey -Name "AntiFakeXML_Startup" -Value $startupCommand -Type String
    Write-Host "✓ User auto-run configured" -ForegroundColor Green
    
    # HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\CurrentVersion\Run
    $machineRunKey = "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Run"
    Set-ItemProperty -Path $machineRunKey -Name "AntiFakeXML_Startup" -Value $startupCommand -Type String
    Write-Host "✓ Machine auto-run configured" -ForegroundColor Green
    
    # Tạo scheduled task để chạy startup script
    Write-Host "Creating scheduled task..." -ForegroundColor Yellow
    
    $taskName = "AntiFakeXML_Startup"
    $taskAction = New-ScheduledTaskAction -Execute "powershell.exe" -Argument "-ExecutionPolicy Bypass -File `"$startupScript`""
    $taskTrigger = New-ScheduledTaskTrigger -AtStartup
    $taskSettings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -RunOnlyIfNetworkAvailable
    
    # Xóa task cũ nếu có
    Unregister-ScheduledTask -TaskName $taskName -Confirm:$false -ErrorAction SilentlyContinue
    
    # Tạo task mới
    Register-ScheduledTask -TaskName $taskName -Action $taskAction -Trigger $taskTrigger -Settings $taskSettings -User "SYSTEM" -RunLevel Highest
    Write-Host "✓ Scheduled task created" -ForegroundColor Green
    
    Write-Host "`n=== Configuration Summary ===" -ForegroundColor Cyan
    Write-Host "✓ Services startup type: Automatic" -ForegroundColor Green
    Write-Host "✓ Recovery options: Restart on failure" -ForegroundColor Green
    Write-Host "✓ Dependencies: BotGuard → SyncGuard" -ForegroundColor Green
    Write-Host "✓ Registry auto-run: User + Machine" -ForegroundColor Green
    Write-Host "✓ Scheduled task: At startup" -ForegroundColor Green
    
    Write-Host "`n=== Auto Startup Configuration Completed ===" -ForegroundColor Green
    Write-Host "Services will now start automatically when:" -ForegroundColor Cyan
    Write-Host "• System boots up" -ForegroundColor White
    Write-Host "• User logs in" -ForegroundColor White
    Write-Host "• New exe files are detected" -ForegroundColor White
    Write-Host "• Services fail and restart" -ForegroundColor White
}
catch {
    Write-Error "Error during configuration: $_"
    Read-Host "Press Enter to exit"
    exit 1
}

Read-Host "`nPress Enter to exit"
