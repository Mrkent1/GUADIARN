using System;
using System.Collections.Generic;
using System.Net.Http;
using System.Text.Json;
using System.Threading.Tasks;
using System.Text.Json.Serialization;
using System.Linq;

namespace AntiFakeXML.Core;

public class SyncthingApiClient
{
    private readonly HttpClient _httpClient;
    private readonly string _baseUrl;
    private readonly string _apiKey;
    
    public SyncthingApiClient(string baseUrl = "http://127.0.0.1:8384", string apiKey = "")
    {
        _httpClient = new HttpClient();
        _baseUrl = baseUrl.TrimEnd('/');
        _apiKey = apiKey;
        
        if (!string.IsNullOrEmpty(_apiKey))
        {
            _httpClient.DefaultRequestHeaders.Add("X-API-Key", _apiKey);
        }
    }
    
    public async Task<SyncthingSystemStatus> GetSystemStatusAsync()
    {
        try
        {
            var response = await _httpClient.GetAsync($"{_baseUrl}/rest/system/status");
            if (response.IsSuccessStatusCode)
            {
                var json = await response.Content.ReadAsStringAsync();
                return JsonSerializer.Deserialize<SyncthingSystemStatus>(json) ?? new SyncthingSystemStatus();
            }
        }
        catch (Exception ex)
        {
            Log.Error($"syncthing-api-error system-status {ex.Message}");
        }
        
        return new SyncthingSystemStatus();
    }
    
    public async Task<List<SyncthingDevice>> GetDevicesAsync()
    {
        try
        {
            var response = await _httpClient.GetAsync($"{_baseUrl}/rest/system/connections");
            if (response.IsSuccessStatusCode)
            {
                var json = await response.Content.ReadAsStringAsync();
                var connections = JsonSerializer.Deserialize<SyncthingConnections>(json);
                return connections?.Devices ?? new List<SyncthingDevice>();
            }
        }
        catch (Exception ex)
        {
            Log.Error($"syncthing-api-error devices {ex.Message}");
        }
        
        return new List<SyncthingDevice>();
    }
    
    public async Task<SyncthingFolderStatus> GetFolderStatusAsync()
    {
        try
        {
            var response = await _httpClient.GetAsync($"{_baseUrl}/rest/system/folders");
            if (response.IsSuccessStatusCode)
            {
                var json = await response.Content.ReadAsStringAsync();
                var folders = JsonSerializer.Deserialize<List<SyncthingFolder>>(json);
                return new SyncthingFolderStatus { Folders = folders ?? new List<SyncthingFolder>() };
            }
        }
        catch (Exception ex)
        {
            Log.Error($"syncthing-api-error folders {ex.Message}");
        }
        
        return new SyncthingFolderStatus();
    }
    
    /// <summary>
    /// Thêm file XML mới vào folder Syncthing
    /// </summary>
    public async Task<XmlUploadResult> AddXmlFileAsync(string folderId, string xmlFilePath, string targetFileName = "")
    {
        try
        {
            // Kiểm tra file tồn tại
            if (!File.Exists(xmlFilePath))
            {
                return new XmlUploadResult 
                { 
                    Success = false, 
                    ErrorMessage = $"File không tồn tại: {xmlFilePath}" 
                };
            }
            
            // Kiểm tra file có phải XML không
            if (!await ValidateXmlFileAsync(xmlFilePath))
            {
                return new XmlUploadResult 
                { 
                    Success = false, 
                    ErrorMessage = "File không phải XML hợp lệ" 
                };
            }
            
            // Lấy thông tin folder
            var folderStatus = await GetFolderStatusAsync();
            var targetFolder = folderStatus.Folders.FirstOrDefault(f => f.Id == folderId);
            
            if (targetFolder == null)
            {
                return new XmlUploadResult 
                { 
                    Success = false, 
                    ErrorMessage = $"Không tìm thấy folder: {folderId}" 
                };
            }
            
            // Tạo tên file mới nếu không có
            if (string.IsNullOrEmpty(targetFileName))
            {
                targetFileName = Path.GetFileName(xmlFilePath);
            }
            
            // Tạo đường dẫn đích
            var targetPath = Path.Combine(targetFolder.Path, targetFileName);
            
            // Copy file vào folder Syncthing
            File.Copy(xmlFilePath, targetPath, true);
            
            // Trigger rescan để Syncthing nhận diện file mới
            await TriggerFolderRescanAsync(folderId);
            
            Log.Info($"xml-file-added folder={folderId} file={targetFileName} path={targetPath}");
            
            return new XmlUploadResult 
            { 
                Success = true, 
                FileName = targetFileName,
                FilePath = targetPath,
                FolderId = folderId
            };
        }
        catch (Exception ex)
        {
            Log.Error($"xml-add-error {ex.Message}");
            return new XmlUploadResult 
            { 
                Success = false, 
                ErrorMessage = ex.Message 
            };
        }
    }
    
    /// <summary>
    /// Upload file XML qua HTTP POST
    /// </summary>
    public async Task<XmlUploadResult> UploadXmlFileAsync(string folderId, Stream xmlStream, string fileName)
    {
        try
        {
            // Kiểm tra tên file
            if (string.IsNullOrEmpty(fileName))
            {
                return new XmlUploadResult 
                { 
                    Success = false, 
                    ErrorMessage = "Tên file không được để trống" 
                };
            }
            
            // Lấy thông tin folder
            var folderStatus = await GetFolderStatusAsync();
            var targetFolder = folderStatus.Folders.FirstOrDefault(f => f.Id == folderId);
            
            if (targetFolder == null)
            {
                return new XmlUploadResult 
                { 
                    Success = false, 
                    ErrorMessage = $"Không tìm thấy folder: {folderId}" 
                };
            }
            
            // Tạo đường dẫn đích
            var targetPath = Path.Combine(targetFolder.Path, fileName);
            
            // Lưu file từ stream
            using (var fileStream = File.Create(targetPath))
            {
                await xmlStream.CopyToAsync(fileStream);
            }
            
            // Trigger rescan để Syncthing nhận diện file mới
            await TriggerFolderRescanAsync(folderId);
            
            Log.Info($"xml-file-uploaded folder={folderId} file={fileName} path={targetPath}");
            
            return new XmlUploadResult 
            { 
                Success = true, 
                FileName = fileName,
                FilePath = targetPath,
                FolderId = folderId
            };
        }
        catch (Exception ex)
        {
            Log.Error($"xml-upload-error {ex.Message}");
            return new XmlUploadResult 
            { 
                Success = false, 
                ErrorMessage = ex.Message 
            };
        }
    }
    
    /// <summary>
    /// Kiểm tra file XML có hợp lệ không
    /// </summary>
    private async Task<bool> ValidateXmlFileAsync(string filePath)
    {
        try
        {
            var content = await File.ReadAllTextAsync(filePath);
            return content.TrimStart().StartsWith("<?xml") || content.TrimStart().StartsWith("<");
        }
        catch
        {
            return false;
        }
    }
    
    /// <summary>
    /// Trigger rescan folder để Syncthing nhận diện file mới
    /// </summary>
    private async Task<bool> TriggerFolderRescanAsync(string folderId)
    {
        try
        {
            var response = await _httpClient.PostAsync($"{_baseUrl}/rest/db/scan?folder={folderId}", null);
            return response.IsSuccessStatusCode;
        }
        catch (Exception ex)
        {
            Log.Error($"folder-rescan-error {ex.Message}");
            return false;
        }
    }
    
    /// <summary>
    /// Tạo folder mới trong Syncthing
    /// </summary>
    public async Task<FolderCreationResult> CreateFolderAsync(string folderLabel, string folderPath, string folderType = "sendreceive")
    {
        try
        {
            // Kiểm tra folder path có tồn tại không
            if (!Directory.Exists(folderPath))
            {
                Directory.CreateDirectory(folderPath);
            }
            
            // Tạo folder config cho Syncthing
            var folderConfig = new
            {
                id = Guid.NewGuid().ToString("N"),
                label = folderLabel,
                path = folderPath,
                type = folderType,
                devices = new object[0],
                rescanIntervalS = 3600,
                fsWatcherEnabled = true,
                fsWatcherDelayS = 10,
                ignorePerms = false,
                autoNormalize = true
            };
            
            var json = JsonSerializer.Serialize(folderConfig);
            var content = new StringContent(json, System.Text.Encoding.UTF8, "application/json");
            
            var response = await _httpClient.PostAsync($"{_baseUrl}/rest/system/folders", content);
            
            if (response.IsSuccessStatusCode)
            {
                Log.Info($"folder-created label={folderLabel} path={folderPath}");
                return new FolderCreationResult 
                { 
                    Success = true, 
                    FolderId = folderConfig.id,
                    FolderPath = folderPath,
                    FolderLabel = folderLabel
                };
            }
            else
            {
                var errorContent = await response.Content.ReadAsStringAsync();
                Log.Error($"folder-creation-failed status={response.StatusCode} error={errorContent}");
                return new FolderCreationResult 
                { 
                    Success = false, 
                    ErrorMessage = $"HTTP {response.StatusCode}: {errorContent}" 
                };
            }
        }
        catch (Exception ex)
        {
            Log.Error($"folder-creation-error {ex.Message}");
            return new FolderCreationResult 
            { 
                Success = false, 
                ErrorMessage = ex.Message 
            };
        }
    }
    
    public void Dispose()
    {
        _httpClient?.Dispose();
    }
}

// Syncthing API Models
public class SyncthingSystemStatus
{
    [JsonPropertyName("version")]
    public string Version { get; set; } = "";
    
    [JsonPropertyName("startTime")]
    public DateTime StartTime { get; set; }
    
    [JsonPropertyName("myID")]
    public string MyId { get; set; } = "";
    
    [JsonPropertyName("goVersion")]
    public string GoVersion { get; set; } = "";
    
    [JsonPropertyName("os")]
    public string Os { get; set; } = "";
    
    [JsonPropertyName("arch")]
    public string Arch { get; set; } = "";
}

public class SyncthingConnections
{
    [JsonPropertyName("connections")]
    public Dictionary<string, SyncthingDevice> Connections { get; set; } = new();
    
    public List<SyncthingDevice> Devices => Connections.Values.ToList();
}

public class SyncthingDevice
{
    [JsonPropertyName("id")]
    public string Id { get; set; } = "";
    
    [JsonPropertyName("name")]
    public string Name { get; set; } = "";
    
    [JsonPropertyName("addresses")]
    public List<string> Addresses { get; set; } = new();
    
    [JsonPropertyName("compression")]
    public string Compression { get; set; } = "";
    
    [JsonPropertyName("certName")]
    public string CertName { get; set; } = "";
    
    [JsonPropertyName("version")]
    public string Version { get; set; } = "";
    
    [JsonPropertyName("type")]
    public string Type { get; set; } = "";
    
    [JsonPropertyName("connected")]
    public bool Connected { get; set; }
    
    [JsonPropertyName("inBytesTotal")]
    public long InBytesTotal { get; set; }
    
    [JsonPropertyName("outBytesTotal")]
    public long OutBytesTotal { get; set; }
    
    public string GetPrimaryAddress()
    {
        return Addresses.FirstOrDefault() ?? "Không xác định";
    }
    
    public string GetDisplayName()
    {
        return !string.IsNullOrEmpty(Name) ? Name : Id;
    }
}

public class SyncthingFolderStatus
{
    public List<SyncthingFolder> Folders { get; set; } = new();
}

public class SyncthingFolder
{
    [JsonPropertyName("id")]
    public string Id { get; set; } = "";
    
    [JsonPropertyName("label")]
    public string Label { get; set; } = "";
    
    [JsonPropertyName("path")]
    public string Path { get; set; } = "";
    
    [JsonPropertyName("type")]
    public string Type { get; set; } = "";
    
    [JsonPropertyName("devices")]
    public List<SyncthingFolderDevice> Devices { get; set; } = new();
    
    [JsonPropertyName("rescanIntervalS")]
    public int RescanIntervalS { get; set; }
    
    [JsonPropertyName("fsWatcherEnabled")]
    public bool FsWatcherEnabled { get; set; }
    
    [JsonPropertyName("fsWatcherDelayS")]
    public int FsWatcherDelayS { get; set; }
    
    [JsonPropertyName("ignorePerms")]
    public bool IgnorePerms { get; set; }
    
    [JsonPropertyName("autoNormalize")]
    public bool AutoNormalize { get; set; }
}

public class SyncthingFolderDevice
{
    [JsonPropertyName("deviceID")]
    public string DeviceId { get; set; } = "";
    
    [JsonPropertyName("introducedBy")]
    public string IntroducedBy { get; set; } = "";
    
    [JsonPropertyName("encryptionPassword")]
    public string EncryptionPassword { get; set; } = "";
    
    [JsonPropertyName("skipIntroductionRemoval")]
    public bool SkipIntroductionRemoval { get; set; }
}

/// <summary>
/// Kết quả upload file XML
/// </summary>
public class XmlUploadResult
{
    /// <summary>
    /// Upload thành công hay không
    /// </summary>
    public bool Success { get; set; }
    
    /// <summary>
    /// Tên file đã upload
    /// </summary>
    public string FileName { get; set; } = "";
    
    /// <summary>
    /// Đường dẫn file đã lưu
    /// </summary>
    public string FilePath { get; set; } = "";
    
    /// <summary>
    /// ID của folder chứa file
    /// </summary>
    public string FolderId { get; set; } = "";
    
    /// <summary>
    /// Thông báo lỗi nếu có
    /// </summary>
    public string ErrorMessage { get; set; } = "";
    
    /// <summary>
    /// Thời gian upload
    /// </summary>
    public DateTime UploadTime { get; set; } = DateTime.Now;
}

/// <summary>
/// Kết quả tạo folder mới
/// </summary>
public class FolderCreationResult
{
    /// <summary>
    /// Tạo folder thành công hay không
    /// </summary>
    public bool Success { get; set; }
    
    /// <summary>
    /// ID của folder đã tạo
    /// </summary>
    public string FolderId { get; set; } = "";
    
    /// <summary>
    /// Đường dẫn folder đã tạo
    /// </summary>
    public string FolderPath { get; set; } = "";
    
    /// <summary>
    /// Label của folder đã tạo
    /// </summary>
    public string FolderLabel { get; set; } = "";
    
    /// <summary>
    /// Thông báo lỗi nếu có
    /// </summary>
    public string ErrorMessage { get; set; } = "";
    
    /// <summary>
    /// Thời gian tạo folder
    /// </summary>
    public DateTime CreationTime { get; set; } = DateTime.Now;
}
