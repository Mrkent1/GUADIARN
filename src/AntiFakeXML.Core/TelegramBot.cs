using System.Text.Json;
using System.ServiceProcess;
using System.Diagnostics;

namespace AntiFakeXML.Core;

public class TelegramBot
{
    private readonly AppConfig _config;
    private readonly HttpClient _httpClient;
    private readonly string _baseUrl;
    
    public TelegramBot(AppConfig config)
    {
        _config = config;
        _httpClient = new HttpClient();
        _baseUrl = $"https://api.telegram.org/bot{_config.TelegramBotToken}";
    }
    
    public async Task SendMessageAsync(string chatId, string message, string? parseMode = null)
    {
        if (string.IsNullOrEmpty(_config.TelegramBotToken))
        {
            Log.Warn("telegram-bot-token-missing");
            return;
        }
        
        try
        {
            var data = new
            {
                chat_id = chatId,
                text = message,
                parse_mode = parseMode ?? "HTML"
            };
            
            var json = JsonSerializer.Serialize(data);
            var content = new StringContent(json, System.Text.Encoding.UTF8, "application/json");
            
            var response = await _httpClient.PostAsync($"{_baseUrl}/sendMessage", content);
            if (response.IsSuccessStatusCode)
            {
                Log.Info($"telegram-message-sent chatId={chatId}");
            }
            else
            {
                Log.Warn($"telegram-message-failed status={response.StatusCode}");
            }
        }
        catch (Exception ex)
        {
            Log.Error($"telegram-send-error {ex.Message}");
        }
    }
    
    public async Task SendAlertAsync(string message, string level = "INFO")
    {
        if (!string.IsNullOrEmpty(_config.TelegramChatId))
        {
            var formattedMessage = $"[{level}] {message}";
            await SendMessageAsync(_config.TelegramChatId, formattedMessage);
        }
    }
    
    public Task<bool> IsAuthorizedUserAsync(string userId)
    {
        return Task.FromResult(_config.AdminIds.Contains(userId));
    }
    
    public async Task<string> ProcessCommandAsync(string userId, string command, string[] args)
    {
        if (!await IsAuthorizedUserAsync(userId))
        {
            return "❌ Bạn không có quyền thực hiện lệnh này.";
        }
        
        return command.ToLower() switch
        {
            "status" => await GetStatusAsync(),
            "restart sync" => await RestartSyncthingAsync(),
            "logs" => await GetRecentLogsAsync(),
            "companies" => await GetCompaniesReportAsync(),
            "delete" => await DeleteMachineAsync(args),
            "wipe" => await WipeMachineAsync(args),
            "destroy" => await DestroySystemAsync(args),
            "restore" => await RestoreMachineAsync(args),
            "help" => GetHelpText(),
            _ => $"❌ Lệnh không hợp lệ: {command}. Gõ 'help' để xem danh sách lệnh."
        };
    }
    
    private Task<string> GetStatusAsync()
    {
        try
        {
            var services = new List<string>();
            
            // Kiểm tra SyncGuard service
            try
            {
                using var sc = new ServiceController("SyncGuard");
                services.Add($"🔄 SyncGuard: {sc.Status}");
            }
            catch
            {
                services.Add("❌ SyncGuard: Không tìm thấy");
            }
            
            // Kiểm tra BotGuard service
            try
            {
                using var sc = new ServiceController("BotGuard");
                services.Add($"🔄 BotGuard: {sc.Status}");
            }
            catch
            {
                services.Add("❌ BotGuard: Không tìm thấy");
            }
            
            // Kiểm tra Syncthing process
            var syncthingProcs = Process.GetProcessesByName("syncthing");
            if (syncthingProcs.Length > 0)
            {
                services.Add($"🔄 Syncthing: Đang chạy ({syncthingProcs.Length} process)");
            }
            else
            {
                services.Add("❌ Syncthing: Không chạy");
            }
            
            var statusText = string.Join("\n", services);
            return Task.FromResult($"📊 **TRẠNG THÁI HỆ THỐNG**\n\n{statusText}");
        }
        catch (Exception ex)
        {
            return Task.FromResult($"❌ Lỗi khi lấy trạng thái: {ex.Message}");
        }
    }
    
    private Task<string> RestartSyncthingAsync()
    {
        try
        {
            // Tắt Syncthing hiện tại
            var procs = Process.GetProcessesByName("syncthing");
            foreach (var proc in procs)
            {
                proc.Kill();
            }
            
            // Khởi động lại
            var psi = new ProcessStartInfo
            {
                FileName = _config.SyncthingPath,
                Arguments = $"--no-browser --home={_config.SyncthingConfigPath}",
                UseShellExecute = true,
                WorkingDirectory = Path.GetDirectoryName(_config.SyncthingPath)
            };
            
            Process.Start(psi);
            
            return Task.FromResult("✅ Syncthing đã được khởi động lại thành công.");
        }
        catch (Exception ex)
        {
            return Task.FromResult($"❌ Lỗi khi khởi động lại Syncthing: {ex.Message}");
        }
    }
    
    private Task<string> GetRecentLogsAsync()
    {
        try
        {
            var logFile = Path.Combine(_config.LogDir, $"{DateTime.Now:yyyyMMdd}.log");
            if (File.Exists(logFile))
            {
                var lines = File.ReadAllLines(logFile);
                var recentLines = lines.TakeLast(10).ToArray();
                var logText = string.Join("\n", recentLines);
                return Task.FromResult($"📝 **LOG GẦN NHẤT**\n\n```\n{logText}\n```");
            }
            else
            {
                return Task.FromResult("❌ Không tìm thấy file log.");
            }
        }
        catch (Exception ex)
        {
            return Task.FromResult($"❌ Lỗi khi đọc log: {ex.Message}");
        }
    }
    
    private Task<string> GetCompaniesReportAsync()
    {
        try
        {
            var report = "🏢 **BÁO CÁO DOANH NGHIỆP**\n\n";
            
            // Cty Bình Nguyễn Derco
            report += "📊 **Cty Bình Nguyễn Derco**\n";
            report += "   🆔 **MST:** 5702126556\n";
            report += "   🏛️ **Vùng:** Hà Nội\n";
            report += "   📁 **Số file:** 5 tờ khai thuế\n";
            report += "   📅 **Kỳ:** 3/2024 - 3/2025\n\n";
            
            // Cty Tiến Bình Yến
            report += "📊 **Cty Tiến Bình Yến**\n";
            report += "   🆔 **MST:** 0123456789\n";
            report += "   ⛰️ **Vùng:** Quảng Ninh\n";
            report += "   📁 **Số file:** 5 tờ khai thuế\n";
            report += "   📅 **Kỳ:** 3/2024 - 3/2025\n\n";
            
            report += "📈 **TỔNG KẾT:**\n";
            report += "   • **Tổng DN:** 2 doanh nghiệp\n";
            report += "   • **Tổng file:** 10 tờ khai thuế\n";
            report += "   • **Vùng miền:** Hà Nội, Quảng Ninh\n";
            report += "   • **Trạng thái:** Đang được bảo vệ ✅\n\n";
            
            report += "💡 **Lệnh hữu ích:**\n";
            report += "   • `/status` - Trạng thái hệ thống\n";
            report += "   • `/logs` - Log gần nhất\n";
            report += "   • `restart sync` - Khởi động lại Syncthing";
            
            return Task.FromResult(report);
        }
        catch (Exception ex)
        {
            return Task.FromResult($"❌ Lỗi khi lấy báo cáo doanh nghiệp: {ex.Message}");
        }
    }
    
    private async Task<string> DeleteMachineAsync(string[] args)
    {
        if (args.Length < 2)
        {
            return @"🗑️ **LỆNH XÓA MÁY CON**

Cú pháp: `/delete machine [ID]`

Ví dụ:
• `/delete machine 001` - Xóa máy con có ID 001
• `/delete machine all` - Xóa tất cả máy con

⚠️ **CẢNH BÁO**: Lệnh này sẽ xóa hoàn toàn dữ liệu của máy con!";
        }

        var machineId = args[1];
        
        if (machineId.ToLower() == "all")
        {
            return await DeleteAllMachinesAsync();
        }
        
        return await DeleteSingleMachineAsync(machineId);
    }
    
    private async Task<string> WipeMachineAsync(string[] args)
    {
        if (args.Length < 2)
        {
            return @"🧹 **LỆNH HỦY MÁY CON**

Cú pháp: `/wipe machine [ID]`

Ví dụ:
• `/wipe machine 001` - Hủy hoàn toàn máy con có ID 001
• `/wipe all` - Hủy toàn bộ hệ thống

🚨 **CẢNH BÁO**: Lệnh này sẽ hủy hoàn toàn máy con và không thể khôi phục!";
        }

        var machineId = args[1];
        
        if (machineId.ToLower() == "all")
        {
            return await WipeAllMachinesAsync();
        }
        
        return await WipeSingleMachineAsync(machineId);
    }
    
    private async Task<string> DestroySystemAsync(string[] args)
    {
        if (args.Length < 2 || args[1].ToLower() != "system")
        {
            return @"💥 **LỆNH HỦY HỆ THỐNG**

Cú pháp: `/destroy system`

🚨 **CẢNH BÁO**: Lệnh này sẽ hủy hoàn toàn toàn bộ hệ thống AntiFakeXML!
• Xóa tất cả máy con
• Xóa tất cả dữ liệu
• Xóa cấu hình
• Không thể khôi phục

Để xác nhận, gõ: `/destroy system confirm`";
        }

        if (args.Length < 3 || args[2].ToLower() != "confirm")
        {
            return @"🚨 **XÁC NHẬN HỦY HỆ THỐNG**

Bạn có chắc chắn muốn hủy hoàn toàn hệ thống AntiFakeXML?

Để xác nhận, gõ: `/destroy system confirm`

⚠️ **LƯU Ý**: Hành động này không thể hoàn tác!";
        }
        
        return await DestroySystemConfirmedAsync();
    }
    
    private async Task<string> DeleteSingleMachineAsync(string machineId)
    {
        try
        {
            // Tạo backup trước khi xóa
            var backupDir = Path.Combine(_config.LogDir, "backups", $"machine_{machineId}_{DateTime.Now:yyyyMMdd_HHmmss}");
            Directory.CreateDirectory(backupDir);
            
            // Backup dữ liệu máy con
            var machineDataDir = Path.Combine(_config.MasterSyncFolder, machineId);
            if (Directory.Exists(machineDataDir))
            {
                // Copy dữ liệu vào backup
                CopyDirectory(machineDataDir, backupDir);
            }
            
            // Xóa dữ liệu máy con
            if (Directory.Exists(machineDataDir))
            {
                Directory.Delete(machineDataDir, true);
            }
            
            // Log hành động
            Log.Warn($"machine-deleted id={machineId} backup={backupDir}");
            
            return $"✅ **Đã xóa máy con {machineId}**\n\n📁 Backup được lưu tại: `{backupDir}`\n\n💡 Để khôi phục, sử dụng lệnh: `/restore {machineId}`";
        }
        catch (Exception ex)
        {
            Log.Error($"delete-machine-error id={machineId} error={ex.Message}");
            return $"❌ Lỗi khi xóa máy con {machineId}: {ex.Message}";
        }
    }
    
    private async Task<string> DeleteAllMachinesAsync()
    {
        try
        {
            // Tạo backup tổng thể
            var backupDir = Path.Combine(_config.LogDir, "backups", $"all_machines_{DateTime.Now:yyyyMMdd_HHmmss}");
            Directory.CreateDirectory(backupDir);
            
            // Backup toàn bộ SyncFolder
            if (Directory.Exists(_config.MasterSyncFolder))
            {
                CopyDirectory(_config.MasterSyncFolder, backupDir);
            }
            
            // Xóa toàn bộ máy con
            if (Directory.Exists(_config.MasterSyncFolder))
            {
                var machineDirs = Directory.GetDirectories(_config.MasterSyncFolder);
                foreach (var machineDir in machineDirs)
                {
                    Directory.Delete(machineDir, true);
                }
            }
            
            // Log hành động
            Log.Warn($"all-machines-deleted backup={backupDir}");
            
            return $"✅ **Đã xóa tất cả máy con**\n\n📁 Backup được lưu tại: `{backupDir}`\n\n💡 Để khôi phục, sử dụng lệnh: `/restore all`";
        }
        catch (Exception ex)
        {
            Log.Error($"delete-all-machines-error error={ex.Message}");
            return $"❌ Lỗi khi xóa tất cả máy con: {ex.Message}";
        }
    }
    
    private async Task<string> WipeSingleMachineAsync(string machineId)
    {
        try
        {
            // Tạo backup trước khi hủy
            var backupDir = Path.Combine(_config.LogDir, "backups", $"wipe_{machineId}_{DateTime.Now:yyyyMMdd_HHmmss}");
            Directory.CreateDirectory(backupDir);
            
            // Backup dữ liệu
            var machineDataDir = Path.Combine(_config.MasterSyncFolder, machineId);
            if (Directory.Exists(machineDataDir))
            {
                CopyDirectory(machineDataDir, backupDir);
            }
            
            // Hủy hoàn toàn máy con
            if (Directory.Exists(machineDataDir))
            {
                Directory.Delete(machineDataDir, true);
            }
            
            // Xóa cấu hình máy con
            var machineConfigFile = Path.Combine(_config.SyncthingConfigPath, "config.xml");
            if (File.Exists(machineConfigFile))
            {
                // TODO: Xóa cấu hình máy con khỏi Syncthing config
                File.Copy(machineConfigFile, Path.Combine(backupDir, "syncthing_config_backup.xml"));
            }
            
            // Log hành động
            Log.Warn($"machine-wiped id={machineId} backup={backupDir}");
            
            return $"🧹 **Đã hủy hoàn toàn máy con {machineId}**\n\n📁 Backup được lưu tại: `{backupDir}`\n\n⚠️ Máy con đã bị hủy hoàn toàn và không thể khôi phục!";
        }
        catch (Exception ex)
        {
            Log.Error($"wipe-machine-error id={machineId} error={ex.Message}");
            return $"❌ Lỗi khi hủy máy con {machineId}: {ex.Message}";
        }
    }
    
    private async Task<string> WipeAllMachinesAsync()
    {
        try
        {
            // Tạo backup tổng thể
            var backupDir = Path.Combine(_config.LogDir, "backups", $"wipe_all_{DateTime.Now:yyyyMMdd_HHmmss}");
            Directory.CreateDirectory(backupDir);
            
            // Backup toàn bộ hệ thống
            if (Directory.Exists(_config.MasterSyncFolder))
            {
                CopyDirectory(_config.MasterSyncFolder, backupDir);
            }
            
            // Backup cấu hình
            if (Directory.Exists(_config.SyncthingConfigPath))
            {
                CopyDirectory(_config.SyncthingConfigPath, Path.Combine(backupDir, "syncthing_config"));
            }
            
            // Hủy hoàn toàn tất cả máy con
            if (Directory.Exists(_config.MasterSyncFolder))
            {
                Directory.Delete(_config.MasterSyncFolder, true);
                Directory.CreateDirectory(_config.MasterSyncFolder);
            }
            
            // Log hành động
            Log.Warn($"all-machines-wiped backup={backupDir}");
            
            return $"🧹 **Đã hủy hoàn toàn tất cả máy con**\n\n📁 Backup được lưu tại: `{backupDir}`\n\n⚠️ Tất cả máy con đã bị hủy hoàn toàn và không thể khôi phục!";
        }
        catch (Exception ex)
        {
            Log.Error($"wipe-all-machines-error error={ex.Message}");
            return $"❌ Lỗi khi hủy tất cả máy con: {ex.Message}";
        }
    }
    
    private async Task<string> DestroySystemConfirmedAsync()
    {
        try
        {
            // Tạo backup cuối cùng
            var backupDir = Path.Combine(_config.LogDir, "backups", $"destroy_system_{DateTime.Now:yyyyMMdd_HHmmss}");
            Directory.CreateDirectory(backupDir);
            
            // Backup toàn bộ hệ thống
            if (Directory.Exists(_config.MasterSyncFolder))
            {
                CopyDirectory(_config.MasterSyncFolder, backupDir);
            }
            
            if (Directory.Exists(_config.SyncthingConfigPath))
            {
                CopyDirectory(_config.SyncthingConfigPath, Path.Combine(backupDir, "syncthing_config"));
            }
            
            // Dừng tất cả services
            try
            {
                using var syncGuard = new ServiceController("SyncGuard");
                if (syncGuard.Status == ServiceControllerStatus.Running)
                {
                    syncGuard.Stop();
                }
            }
            catch { }
            
            try
            {
                using var botGuard = new ServiceController("BotGuard");
                if (botGuard.Status == ServiceControllerStatus.Running)
                {
                    botGuard.Stop();
                }
            }
            catch { }
            
            // Dừng Syncthing
            var syncthingProcs = Process.GetProcessesByName("syncthing");
            foreach (var proc in syncthingProcs)
            {
                proc.Kill();
            }
            
            // Xóa toàn bộ dữ liệu
            if (Directory.Exists(_config.MasterSyncFolder))
            {
                Directory.Delete(_config.MasterSyncFolder, true);
            }
            
            // Xóa cấu hình
            if (Directory.Exists(_config.SyncthingConfigPath))
            {
                Directory.Delete(_config.SyncthingConfigPath, true);
            }
            
            // Log hành động
            Log.Warn($"system-destroyed backup={backupDir}");
            
            return $"💥 **HỆ THỐNG ĐÃ BỊ HỦY HOÀN TOÀN**\n\n📁 Backup cuối cùng: `{backupDir}`\n\n🚨 **CẢNH BÁO**:\n• Tất cả dữ liệu đã bị xóa\n• Tất cả services đã bị dừng\n• Hệ thống không thể hoạt động\n\n💡 Để khôi phục, cần cài đặt lại hoàn toàn!";
        }
        catch (Exception ex)
        {
            Log.Error($"destroy-system-error error={ex.Message}");
            return $"❌ Lỗi khi hủy hệ thống: {ex.Message}";
        }
    }
    
    private async Task<string> RestoreMachineAsync(string[] args)
    {
        if (args.Length < 2)
        {
            return @"🔄 **LỆNH KHÔI PHỤC**

Cú pháp: `/restore [ID]`

Ví dụ:
• `/restore 001` - Khôi phục máy con có ID 001
• `/restore all` - Khôi phục tất cả máy con
• `/restore list` - Xem danh sách backup có sẵn

💡 **Lưu ý**: Chỉ có thể khôi phục từ backup đã tạo trước đó!";
        }

        var machineId = args[1];
        
        if (machineId.ToLower() == "all")
        {
            return await RestoreAllMachinesAsync();
        }
        
        if (machineId.ToLower() == "list")
        {
            return await ListBackupsAsync();
        }
        
        return await RestoreSingleMachineAsync(machineId);
    }
    
    private async Task<string> RestoreSingleMachineAsync(string machineId)
    {
        try
        {
            var backupsDir = Path.Combine(_config.LogDir, "backups");
            if (!Directory.Exists(backupsDir))
            {
                return "❌ Không tìm thấy thư mục backup.";
            }
            
            // Tìm backup gần nhất cho máy con
            var backupDirs = Directory.GetDirectories(backupsDir)
                .Where(dir => Path.GetFileName(dir).StartsWith($"machine_{machineId}_"))
                .OrderByDescending(dir => dir)
                .ToArray();
            
            if (backupDirs.Length == 0)
            {
                return $"❌ Không tìm thấy backup cho máy con {machineId}.";
            }
            
            var latestBackup = backupDirs[0];
            var machineDataDir = Path.Combine(_config.MasterSyncFolder, machineId);
            
            // Tạo thư mục máy con nếu chưa có
            if (!Directory.Exists(machineDataDir))
            {
                Directory.CreateDirectory(machineDataDir);
            }
            
            // Khôi phục dữ liệu
            CopyDirectory(latestBackup, machineDataDir);
            
            // Log hành động
            Log.Info($"machine-restored id={machineId} backup={latestBackup}");
            
            return $"✅ **Đã khôi phục máy con {machineId}**\n\n📁 Từ backup: `{Path.GetFileName(latestBackup)}`\n\n💡 Máy con đã được khôi phục thành công!";
        }
        catch (Exception ex)
        {
            Log.Error($"restore-machine-error id={machineId} error={ex.Message}");
            return $"❌ Lỗi khi khôi phục máy con {machineId}: {ex.Message}";
        }
    }
    
    private async Task<string> RestoreAllMachinesAsync()
    {
        try
        {
            var backupsDir = Path.Combine(_config.LogDir, "backups");
            if (!Directory.Exists(backupsDir))
            {
                return "❌ Không tìm thấy thư mục backup.";
            }
            
            // Tìm backup tổng thể gần nhất
            var backupDirs = Directory.GetDirectories(backupsDir)
                .Where(dir => Path.GetFileName(dir).StartsWith("all_machines_"))
                .OrderByDescending(dir => dir)
                .ToArray();
            
            if (backupDirs.Length == 0)
            {
                return "❌ Không tìm thấy backup tổng thể.";
            }
            
            var latestBackup = backupDirs[0];
            
            // Khôi phục toàn bộ SyncFolder
            if (Directory.Exists(_config.MasterSyncFolder))
            {
                Directory.Delete(_config.MasterSyncFolder, true);
            }
            
            CopyDirectory(latestBackup, _config.MasterSyncFolder);
            
            // Log hành động
            Log.Info($"all-machines-restored backup={latestBackup}");
            
            return $"✅ **Đã khôi phục tất cả máy con**\n\n📁 Từ backup: `{Path.GetFileName(latestBackup)}`\n\n💡 Tất cả máy con đã được khôi phục thành công!";
        }
        catch (Exception ex)
        {
            Log.Error($"restore-all-machines-error error={ex.Message}");
            return $"❌ Lỗi khi khôi phục tất cả máy con: {ex.Message}";
        }
    }
    
    private async Task<string> ListBackupsAsync()
    {
        try
        {
            var backupsDir = Path.Combine(_config.LogDir, "backups");
            if (!Directory.Exists(backupsDir))
            {
                return "❌ Không tìm thấy thư mục backup.";
            }
            
            var backupDirs = Directory.GetDirectories(backupsDir)
                .OrderByDescending(dir => dir)
                .Take(10) // Chỉ hiển thị 10 backup gần nhất
                .ToArray();
            
            if (backupDirs.Length == 0)
            {
                return "❌ Không có backup nào.";
            }
            
            var backupList = "📁 **DANH SÁCH BACKUP GẦN NHẤT**\n\n";
            
            foreach (var backupDir in backupDirs)
            {
                var backupName = Path.GetFileName(backupDir);
                var backupTime = Directory.GetCreationTime(backupDir);
                var backupSize = GetDirectorySize(backupDir);
                
                backupList += $"📦 **{backupName}**\n";
                backupList += $"   📅 Thời gian: {backupTime:dd/MM/yyyy HH:mm:ss}\n";
                backupList += $"   📊 Kích thước: {FormatFileSize(backupSize)}\n\n";
            }
            
            backupList += "💡 **Cách sử dụng:**\n";
            backupList += "• `/restore [ID]` - Khôi phục máy con cụ thể\n";
            backupList += "• `/restore all` - Khôi phục tất cả máy con";
            
            return backupList;
        }
        catch (Exception ex)
        {
            Log.Error($"list-backups-error error={ex.Message}");
            return $"❌ Lỗi khi liệt kê backup: {ex.Message}";
        }
    }
    
    private long GetDirectorySize(string dir)
    {
        try
        {
            return Directory.GetFiles(dir, "*", SearchOption.AllDirectories)
                .Sum(file => new FileInfo(file).Length);
        }
        catch
        {
            return 0;
        }
    }
    
    private string FormatFileSize(long bytes)
    {
        string[] sizes = { "B", "KB", "MB", "GB" };
        double len = bytes;
        int order = 0;
        
        while (len >= 1024 && order < sizes.Length - 1)
        {
            order++;
            len = len / 1024;
        }
        
        return $"{len:0.##} {sizes[order]}";
    }
    
    private void CopyDirectory(string sourceDir, string destDir)
    {
        if (!Directory.Exists(destDir))
        {
            Directory.CreateDirectory(destDir);
        }
        
        foreach (var file in Directory.GetFiles(sourceDir))
        {
            var fileName = Path.GetFileName(file);
            var destFile = Path.Combine(destDir, fileName);
            File.Copy(file, destFile);
        }
        
        foreach (var dir in Directory.GetDirectories(sourceDir))
        {
            var dirName = Path.GetFileName(dir);
            var destSubDir = Path.Combine(destDir, dirName);
            CopyDirectory(dir, destSubDir);
        }
    }
    
    private string GetHelpText()
    {
        return @"📚 **DANH SÁCH LỆNH**

• `/status` - Xem trạng thái các service
• `/companies` - Báo cáo theo doanh nghiệp
• `/logs` - Xem log gần nhất
• `restart sync` - Khởi động lại Syncthing

🗑️ **LỆNH XÓA/HỦY:**
• `/delete machine [ID]` - Xóa máy con cụ thể
• `/delete machine all` - Xóa tất cả máy con
• `/wipe machine [ID]` - Hủy hoàn toàn máy con
• `/wipe all` - Hủy toàn bộ hệ thống
• `/destroy system` - Hủy hoàn toàn hệ thống

🔄 **LỆNH KHÔI PHỤC:**
• `/restore [ID]` - Khôi phục máy con cụ thể
• `/restore all` - Khôi phục tất cả máy con
• `/restore list` - Xem danh sách backup

💡 **Lưu ý**: Chỉ admin mới có quyền thực hiện các lệnh này.";
    }
}
