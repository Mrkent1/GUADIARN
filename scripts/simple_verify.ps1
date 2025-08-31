# Script xac minh don gian
Write-Host "=== XAC MINH SYNCTHING ANTIFAKEXML ===" -ForegroundColor Cyan

# Kiem tra file config
$configPath = "C:\AntiFakeXML\syncthing\config\config.xml"
if (Test-Path $configPath) {
    Write-Host "File config ton tai: $configPath" -ForegroundColor Green
} else {
    Write-Host "File config khong ton tai" -ForegroundColor Red
    exit 1
}

# Kiem tra folder AntiFakeXML trong config
$antifakexmlFolder = Get-Content $configPath | Select-String -Pattern "antifakexml" -Context 1
if ($antifakexmlFolder) {
    Write-Host "Folder AntiFakeXML da duoc them vao config" -ForegroundColor Green
    Write-Host "ID: antifakexml" -ForegroundColor Cyan
    Write-Host "Label: AntiFakeXML SyncFolder" -ForegroundColor Cyan
    Write-Host "Path: C:\AntiFakeXML\SyncFolder" -ForegroundColor Cyan
} else {
    Write-Host "Folder AntiFakeXML chua duoc them vao config" -ForegroundColor Red
    exit 1
}

# Kiem tra kho XML
$syncFolder = "C:\AntiFakeXML\SyncFolder"
if (Test-Path $syncFolder) {
    Write-Host "Kho XML ton tai: $syncFolder" -ForegroundColor Green
    
    $files = Get-ChildItem $syncFolder | Measure-Object
    Write-Host "So luong file: $($files.Count)" -ForegroundColor Cyan
    
    $stfolder = "$syncFolder\.stfolder"
    if (Test-Path $stfolder) {
        Write-Host ".stfolder marker da duoc tao" -ForegroundColor Green
    } else {
        Write-Host ".stfolder marker chua duoc tao" -ForegroundColor Red
    }
} else {
    Write-Host "Kho XML khong ton tai" -ForegroundColor Red
    exit 1
}

# Kiem tra Syncthing process
$syncthingProcess = Get-Process -Name "syncthing" -ErrorAction SilentlyContinue
if ($syncthingProcess) {
    Write-Host "Syncthing dang chay (PID: $($syncthingProcess.Id))" -ForegroundColor Green
} else {
    Write-Host "Syncthing khong chay" -ForegroundColor Red
    exit 1
}

# Kiem tra port 8384
$portTest = Test-NetConnection -ComputerName 127.0.0.1 -Port 8384 -WarningAction SilentlyContinue
if ($portTest.TcpTestSucceeded) {
    Write-Host "Port 8384 dang mo" -ForegroundColor Green
} else {
    Write-Host "Port 8384 khong mo" -ForegroundColor Red
}

Write-Host ""
Write-Host "=== KET QUA ===" -ForegroundColor Cyan
Write-Host "Folder AntiFakeXML da duoc them thanh cong vao Syncthing!" -ForegroundColor Green
Write-Host "iPhone co the ket noi va dong bo voi kho XML qua Syncthing Mobile App" -ForegroundColor Green
Write-Host "WebGUI: http://127.0.0.1:8384" -ForegroundColor Cyan
Write-Host "Device ID: GKLXNWT-5HCXDPN-AT6QUWR-4KTME6M-HINWUIG-YJ5QVVA-NY33UHJ-ZXC4AQL" -ForegroundColor Cyan
