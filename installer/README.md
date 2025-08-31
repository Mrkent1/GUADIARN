# AntiFakeXML P1 - Installer Package with Auto Startup

## Installation
1. Extract installer folder
2. Run PowerShell as Administrator
3. Run: .\install.ps1

## Auto Startup Features
- **System Boot**: Services start automatically when system boots
- **User Login**: Startup script runs when user logs in
- **File Detection**: Auto-start when new exe files are synced
- **Service Recovery**: Automatic restart on failure
- **Registry Auto-run**: Multiple auto-run mechanisms

## Delete Commands Features
- **Delete Machine**: Remove specific client machine data
- **Wipe Machine**: Completely destroy client machine
- **Destroy System**: Emergency system destruction
- **Backup & Restore**: Automatic backup before deletion
- **Confirmation Dialogs**: Safety confirmations for destructive actions

## Structure
- bin\: Executables
- config\: Configuration
- scripts\: PowerShell scripts (including auto-startup)
- logs\: Log files
- SyncFolder\: Sync folder

## Auto Startup Scripts
- startup.bat: Basic startup script
- startup.ps1: PowerShell startup with admin check
- service_autostart.ps1: Configure service auto-startup
- file_watcher.ps1: Monitor for new exe files
- autorun.reg: Registry auto-run configuration

## Delete Commands Scripts
- test_delete_commands.ps1: Test delete/destroy commands

---
*Auto generated with Auto Startup*
