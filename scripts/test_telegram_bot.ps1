# Test Telegram Bot Commands
Write-Host "=== TEST TELEGRAM BOT COMMANDS ===" -ForegroundColor Green

# Cấu hình
$BOT_TOKEN = "7283723256:AAEqXPiQ-s2sYI8vyhfUyrcq8uL-pRG_UZI"
$CHAT_ID = "-1002980917638"

# Test commands
$commands = @(
    "/start",
    "/status", 
    "/companies",
    "/help",
    "/logs",
    "restart sync"
)

foreach ($cmd in $commands) {
    Write-Host "Testing command: $cmd" -ForegroundColor Yellow
    
    $body = @{
        chat_id = $CHAT_ID
        text = "TEST COMMAND: $cmd`n`nGui tu script test PowerShell"
        parse_mode = "HTML"
    } | ConvertTo-Json
    
    try {
        $response = Invoke-RestMethod -Uri "https://api.telegram.org/bot$BOT_TOKEN/sendMessage" -Method Post -Body $body -ContentType "application/json"
        Write-Host "   Success: Message ID $($response.result.message_id)" -ForegroundColor Green
    }
    catch {
        Write-Host "   Error: $($_.Exception.Message)" -ForegroundColor Red
    }
    
    Start-Sleep -Seconds 2
}

Write-Host "`n=== TEST COMPLETED ===" -ForegroundColor Green
Write-Host "Check Telegram group for bot responses" -ForegroundColor Cyan
