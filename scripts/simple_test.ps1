# Simple Test Telegram Bot
Write-Host "=== SIMPLE TEST TELEGRAM BOT ===" -ForegroundColor Green

$BOT_TOKEN = "7283723256:AAEqXPiQ-s2sYI8vyhfUyrcq8uL-pRG_UZI"
$CHAT_ID = "-1002980917638"

# Test 1: Send message
Write-Host "Test 1: Send simple message" -ForegroundColor Yellow
$body1 = @{
    chat_id = $CHAT_ID
    text = "Hello from PowerShell test script"
} | ConvertTo-Json

try {
    $response1 = Invoke-RestMethod -Uri "https://api.telegram.org/bot$BOT_TOKEN/sendMessage" -Method Post -Body $body1 -ContentType "application/json"
    Write-Host "   Success: Message ID $($response1.result.message_id)" -ForegroundColor Green
}
catch {
    Write-Host "   Error: $($_.Exception.Message)" -ForegroundColor Red
}

Start-Sleep -Seconds 2

# Test 2: Send command
Write-Host "Test 2: Send command /start" -ForegroundColor Yellow
$body2 = @{
    chat_id = $CHAT_ID
    text = "/start"
} | ConvertTo-Json

try {
    $response2 = Invoke-RestMethod -Uri "https://api.telegram.org/bot$BOT_TOKEN/sendMessage" -Method Post -Body $body2 -ContentType "application/json"
    Write-Host "   Success: Message ID $($response2.result.message_id)" -ForegroundColor Green
}
catch {
    Write-Host "   Error: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host "`n=== TEST COMPLETED ===" -ForegroundColor Green
Write-Host "Check Telegram group for responses" -ForegroundColor Cyan
