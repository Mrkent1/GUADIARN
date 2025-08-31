# AntiFakeXML P1 - Test Delete Commands
# Test các lệnh delete/destroy của Telegram Bot

Write-Host "=== AntiFakeXML P1 - Test Delete Commands ===" -ForegroundColor Green

# Load configuration
$configPath = "config\app_config.env"
if (-not (Test-Path $configPath)) {
    Write-Error "Config file not found: $configPath"
    exit 1
}

# Read config
$config = @{}
Get-Content $configPath | ForEach-Object {
    if ($_ -match "^([^=]+)=(.*)$") {
        $config[$matches[1]] = $matches[2]
    }
}

$botToken = $config["TELEGRAM_BOT_TOKEN"]
$chatId = $config["TELEGRAM_CHAT_ID"]
$adminId = $config["TELEGRAM_ADMIN_IDS"]

if (-not $botToken -or -not $chatId) {
    Write-Error "Telegram config not found!"
    exit 1
}

Write-Host "Bot Token: $($botToken.Substring(0, 10))..." -ForegroundColor Cyan
Write-Host "Chat ID: $chatId" -ForegroundColor Cyan
Write-Host "Admin ID: $adminId" -ForegroundColor Cyan

# Test commands
$testCommands = @(
    @{ Command = "delete"; Args = @("machine", "001"); Description = "Delete single machine" },
    @{ Command = "delete"; Args = @("machine", "all"); Description = "Delete all machines" },
    @{ Command = "wipe"; Args = @("machine", "001"); Description = "Wipe single machine" },
    @{ Command = "wipe"; Args = @("all"); Description = "Wipe all machines" },
    @{ Command = "destroy"; Args = @("system"); Description = "Destroy system (without confirm)" },
    @{ Command = "restore"; Args = @("list"); Description = "List backups" },
    @{ Command = "restore"; Args = @("001"); Description = "Restore single machine" },
    @{ Command = "restore"; Args = @("all"); Description = "Restore all machines" }
)

Write-Host "`n=== Testing Delete Commands ===" -ForegroundColor Yellow

foreach ($test in $testCommands) {
    Write-Host "`nTesting: $($test.Description)" -ForegroundColor Cyan
    Write-Host "Command: $($test.Command) $($test.Args -join ' ')" -ForegroundColor White
    
    # Simulate command processing
    $command = $test.Command
    $args = $test.Args
    
    # Create test message
    $message = "Testing command: /$command $($args -join ' ')"
    
    try {
        # Send test message to Telegram
        $telegramUrl = "https://api.telegram.org/bot$botToken/sendMessage"
        $telegramData = @{
            chat_id = $chatId
            text = $message
            parse_mode = "HTML"
        } | ConvertTo-Json
        
        $response = Invoke-RestMethod -Uri $telegramUrl -Method POST -Body $telegramData -ContentType "application/json"
        
        if ($response.ok) {
            Write-Host "✅ Test message sent successfully" -ForegroundColor Green
        } else {
            Write-Host "❌ Failed to send test message" -ForegroundColor Red
        }
    }
    catch {
        Write-Host "❌ Error sending test message: $_" -ForegroundColor Red
    }
    
    Start-Sleep -Seconds 2
}

Write-Host "`n=== Test Summary ===" -ForegroundColor Yellow
Write-Host "✅ All test commands processed" -ForegroundColor Green
Write-Host "📱 Check Telegram for test messages" -ForegroundColor Cyan
Write-Host "💡 Real commands will be processed by BotGuard service" -ForegroundColor Yellow

Write-Host "`n=== Manual Testing Instructions ===" -ForegroundColor Cyan
Write-Host "1. Send these commands to your Telegram bot:" -ForegroundColor White
Write-Host "   • /delete machine 001" -ForegroundColor Yellow
Write-Host "   • /wipe machine 001" -ForegroundColor Yellow
Write-Host "   • /restore list" -ForegroundColor Yellow
Write-Host "   • /destroy system" -ForegroundColor Yellow
Write-Host "2. Check responses in Telegram" -ForegroundColor White
Write-Host "3. Verify backup creation in logs/backups/" -ForegroundColor White

Read-Host "`nPress Enter to exit"
