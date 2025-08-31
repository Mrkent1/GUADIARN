namespace AntiFakeXML.Core;

public class AppConfig
{
    public string MasterSyncFolder { get; set; } = @"C:\AntiFakeXML\SyncFolder";
    public string ManifestPath { get; set; } = @"C:\AntiFakeXML\config\manifest.json";
    public string LogDir { get; set; } = @"C:\AntiFakeXML\logs";
    public bool InitialFullScan { get; set; } = true;
    public string[] InitialScanRoots { get; set; } = new[]
    {
        Environment.GetFolderPath(Environment.SpecialFolder.Desktop),
        Environment.GetFolderPath(Environment.SpecialFolder.MyDocuments),
        @"C:\AntiFakeXML",
        Environment.CurrentDirectory  // Thêm thư mục dự án hiện tại
    };
    
    // Telegram Bot Configuration
    public string TelegramBotToken { get; set; } = "";
    public string TelegramChatId { get; set; } = "";
    public string[] AdminIds { get; set; } = new string[0];
    
    // Syncthing Configuration
    public string SyncthingPath { get; set; } = @"C:\AntiFakeXML\syncthing\syncthing.exe";
    public string SyncthingConfigPath { get; set; } = @"C:\AntiFakeXML\syncthing\config";
    public string SyncthingBaseUrl { get; set; } = "http://127.0.0.1:8384";
    public string SyncthingApiKey { get; set; } = "NyetNTwfaWTmwgHyu75QK6Ykn34VzejW";
    public int SyncthingWebGUIPort { get; set; } = 8384;
    public string SyncthingWebGUIUser { get; set; } = "admin";
    public string SyncthingWebGUIPassword { get; set; } = "admin123";
    
    // Load configuration from environment variables and config file
    public void LoadFromEnvironment()
    {
        // Load từ environment variables trước
        TelegramBotToken = Environment.GetEnvironmentVariable("TELEGRAM_TOKEN") ?? "";
        TelegramChatId = Environment.GetEnvironmentVariable("TELEGRAM_GROUP_ID") ?? "";
        var adminIdsStr = Environment.GetEnvironmentVariable("ADMIN_IDS") ?? "";
        AdminIds = adminIdsStr.Split(',', StringSplitOptions.RemoveEmptyEntries);
        
        // Load app config từ file
        LoadAppConfigFromFile();
        
        // Nếu không có environment variables, load từ config file
        if (string.IsNullOrEmpty(TelegramBotToken) || string.IsNullOrEmpty(TelegramChatId))
        {
            LoadFromConfigFile();
        }
    }
    
    private void LoadAppConfigFromFile()
    {
        try
        {
            var configPath = Path.Combine(Environment.CurrentDirectory, "config", "app_config.env");
            if (File.Exists(configPath))
            {
                var lines = File.ReadAllLines(configPath);
                foreach (var line in lines)
                {
                    if (string.IsNullOrWhiteSpace(line) || line.StartsWith("#"))
                        continue;
                        
                    var parts = line.Split('=', 2);
                    if (parts.Length == 2)
                    {
                        var key = parts[0].Trim();
                        var value = parts[1].Trim();
                        
                        switch (key)
                        {
                            case "MASTER_SYNC_FOLDER":
                                MasterSyncFolder = value;
                                break;
                            case "MANIFEST_PATH":
                                ManifestPath = value;
                                break;
                            case "LOG_DIR":
                                LogDir = value;
                                break;
                            case "SYNCTHING_PATH":
                                SyncthingPath = value;
                                break;
                            case "SYNCTHING_CONFIG_PATH":
                                SyncthingConfigPath = value;
                                break;
                            case "SYNCTHING_BASE_URL":
                                SyncthingBaseUrl = value;
                                break;
                            case "SYNCTHING_WEBGUI_PORT":
                                if (int.TryParse(value, out int port))
                                    SyncthingWebGUIPort = port;
                                break;
                            case "SYNCTHING_WEBGUI_USER":
                                SyncthingWebGUIUser = value;
                                break;
                            case "SYNCTHING_WEBGUI_PASSWORD":
                                SyncthingWebGUIPassword = value;
                                break;
                            case "INITIAL_FULL_SCAN":
                                if (bool.TryParse(value, out bool fullScan))
                                    InitialFullScan = fullScan;
                                break;
                            case "SYNCTHING_API_KEY":
                                SyncthingApiKey = value;
                                break;
                        }
                    }
                }
                
                Log.Info($"app-config-loaded masterFolder={MasterSyncFolder} manifestPath={ManifestPath} logDir={LogDir}");
            }
            else
            {
                Log.Warn("app-config-file-not-found");
            }
        }
        catch (Exception ex)
        {
            Log.Error($"app-config-load-error {ex.Message}");
        }
    }

    private void LoadFromConfigFile()
    {
        try
        {
            var configPath = Path.Combine(Environment.CurrentDirectory, "config", "telegram_config.env");
            if (File.Exists(configPath))
            {
                var lines = File.ReadAllLines(configPath);
                foreach (var line in lines)
                {
                    if (string.IsNullOrWhiteSpace(line) || line.StartsWith("#"))
                        continue;
                        
                    var parts = line.Split('=', 2);
                    if (parts.Length == 2)
                    {
                        var key = parts[0].Trim();
                        var value = parts[1].Trim();
                        
                        switch (key)
                        {
                            case "TELEGRAM_TOKEN":
                                TelegramBotToken = value;
                                break;
                            case "TELEGRAM_GROUP_ID":
                                TelegramChatId = value;
                                break;
                            case "ADMIN_IDS":
                                AdminIds = value.Split(',', StringSplitOptions.RemoveEmptyEntries);
                                break;
                        }
                    }
                }
                
                Log.Info($"telegram-config-loaded token={TelegramBotToken.Substring(0, Math.Min(20, TelegramBotToken.Length))}... chatId={TelegramChatId} adminCount={AdminIds.Length}");
            }
            else
            {
                Log.Warn("telegram-config-file-not-found");
            }
        }
        catch (Exception ex)
        {
            Log.Error($"telegram-config-load-error {ex.Message}");
        }
    }
}