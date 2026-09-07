using System;
using System.Collections.Generic;
using System.Net.Http;
using System.Text;
using System.Text.Json;
using System.Threading.Tasks;
using System.Security.Cryptography;
using System.Security.Principal;

namespace EllenAuth
{
    public class EllenAuthException : Exception
    {
        public EllenAuthException(string msg) : base(msg) { }
    }

    /// <summary>
    /// ELLEN AUTH — Windows Forms (.NET Framework) SDK
    /// Project Raff • Per-key hwid_lock • HWID = WindowsIdentity.GetCurrent().User.Value (SID S-1-5-21-...)
    /// Spec: new EllenAuth(name, ownerid, secret, version, api_url)
    /// </summary>
    public class EllenAuth
    {
        private readonly string name;
        private readonly string ownerid;
        private readonly string secret;
        private readonly string version;
        private readonly string apiUrl;
        private readonly HttpClient http;
        public string SessionToken { get; private set; }
        public bool Initialized { get; private set; }

        public EllenAuth(string name, string ownerid, string secret, string version = "1.0", string apiUrl = "http://localhost:8000")
        {
            this.name = name;
            this.ownerid = ownerid;
            this.secret = secret;
            this.version = version;
            this.apiUrl = apiUrl.TrimEnd('/');
            this.http = new HttpClient();
            if (!string.IsNullOrEmpty(secret))
                http.DefaultRequestHeaders.Add("X-App-Secret", secret);
            if (!string.IsNullOrEmpty(ownerid))
                http.DefaultRequestHeaders.Add("X-Owner-Id", ownerid);
        }

        public static string GetHWID()
        {
            // Exact KeyAuth.cs: WindowsIdentity.GetCurrent().User.Value (SID)
            try
            {
                var sid = WindowsIdentity.GetCurrent()?.User?.Value;
                if (!string.IsNullOrEmpty(sid))
                    return sid;
            }
            catch { }
            // Fallback hash for non-Windows / fallback
            string raw = Environment.MachineName + Environment.ProcessorCount + Environment.UserName;
            using (var sha = SHA256.Create())
            {
                var hash = sha.ComputeHash(Encoding.UTF8.GetBytes(raw));
                return BitConverter.ToString(hash).Replace("-", "").Substring(0, 32).ToLower();
            }
        }

        public async Task<bool> InitAsync()
        {
            var url = $"{apiUrl}/api/v1/{name}/init";
            var payload = new { version = version, secret = secret, ownerid = ownerid };
            var json = JsonSerializer.Serialize(payload);
            var res = await http.PostAsync(url, new StringContent(json, Encoding.UTF8, "application/json"));
            var body = await res.Content.ReadAsStringAsync();
            using (var doc = JsonDocument.Parse(body))
            {
                if (res.IsSuccessStatusCode && doc.RootElement.GetProperty("success").GetBoolean())
                {
                    Initialized = true;
                    return true;
                }
                var msg = doc.RootElement.TryGetProperty("message", out var m) ? m.GetString() : body;
                throw new EllenAuthException($"Init failed: {msg}");
            }
        }

        public async Task<JsonDocument> LicenseAsync(string key, string hwid = null)
        {
            if (string.IsNullOrWhiteSpace(hwid))
                hwid = GetHWID();
            var url = $"{apiUrl}/api/v1/{name}/license";
            var payload = new { key = key, hwid = hwid, version = version, ownerid = ownerid };
            var json = JsonSerializer.Serialize(payload);
            var res = await http.PostAsync(url, new StringContent(json, Encoding.UTF8, "application/json"));
            var body = await res.Content.ReadAsStringAsync();
            var doc = JsonDocument.Parse(body);
            if (res.IsSuccessStatusCode && doc.RootElement.GetProperty("success").GetBoolean())
            {
                if (doc.RootElement.TryGetProperty("session_token", out var tok))
                    SessionToken = tok.GetString();
                return doc;
            }
            var detail = doc.RootElement.TryGetProperty("detail", out var d) ? d.GetString() :
                         doc.RootElement.TryGetProperty("message", out var mm) ? mm.GetString() : body;
            throw new EllenAuthException($"License failed: {detail}");
        }

        public async Task<bool> ValidateAsync()
        {
            if (string.IsNullOrEmpty(SessionToken)) return false;
            var url = $"{apiUrl}/api/v1/{name}/session/validate";
            var payload = new { session_token = SessionToken, ownerid = ownerid };
            var json = JsonSerializer.Serialize(payload);
            var res = await http.PostAsync(url, new StringContent(json, Encoding.UTF8, "application/json"));
            var body = await res.Content.ReadAsStringAsync();
            using (var doc = JsonDocument.Parse(body))
            {
                return res.IsSuccessStatusCode && doc.RootElement.GetProperty("success").GetBoolean();
            }
        }

        public async Task<string> VarAsync(string varId)
        {
            var url = $"{apiUrl}/api/v1/{name}/var";
            var payload = new { var_id = varId, session_token = SessionToken, ownerid = ownerid };
            var json = JsonSerializer.Serialize(payload);
            var res = await http.PostAsync(url, new StringContent(json, Encoding.UTF8, "application/json"));
            var body = await res.Content.ReadAsStringAsync();
            using (var doc = JsonDocument.Parse(body))
            {
                if (res.IsSuccessStatusCode && doc.RootElement.GetProperty("success").GetBoolean())
                    return doc.RootElement.GetProperty("data").GetProperty("value").GetString();
                throw new EllenAuthException($"Var failed: {body}");
            }
        }

        // Optional: Register / Login (mirrors KeyAuth.cs: register/login) — now with subscription (default 'default' level 1 if not given)
        public async Task<JsonDocument> RegisterAsync(string username, string password, string key, string hwid = null, string subscription = null)
        {
            if (string.IsNullOrWhiteSpace(hwid)) hwid = GetHWID();
            var url = $"{apiUrl}/api/v1/{name}/register";
            var payload = new Dictionary<string, object>
            {
                ["username"] = username,
                ["pass"] = password,
                ["key"] = key,
                ["hwid"] = hwid,
                ["ownerid"] = ownerid
            };
            if (!string.IsNullOrWhiteSpace(subscription)) payload["subscription"] = subscription;
            var json2 = JsonSerializer.Serialize(payload);
            var res = await http.PostAsync(url, new StringContent(json2, Encoding.UTF8, "application/json"));
            var body = await res.Content.ReadAsStringAsync();
            var doc = JsonDocument.Parse(body);
            if (res.IsSuccessStatusCode && doc.RootElement.GetProperty("success").GetBoolean())
            {
                if (doc.RootElement.TryGetProperty("session_token", out var tok)) SessionToken = tok.GetString();
                return doc;
            }
            var detail = doc.RootElement.TryGetProperty("detail", out var d) ? d.GetString() : doc.RootElement.TryGetProperty("message", out var m) ? m.GetString() : body;
            throw new EllenAuthException($"Register failed: {detail}");
        }

        public async Task<JsonDocument> LoginAsync(string username, string password, string hwid = null)
        {
            if (string.IsNullOrWhiteSpace(hwid)) hwid = GetHWID();
            var url = $"{apiUrl}/api/v1/{name}/login";
            var payload = new { username = username, pass = password, hwid = hwid, ownerid = ownerid };
            var json = JsonSerializer.Serialize(payload);
            var res = await http.PostAsync(url, new StringContent(json, Encoding.UTF8, "application/json"));
            var body = await res.Content.ReadAsStringAsync();
            var doc = JsonDocument.Parse(body);
            if (res.IsSuccessStatusCode && doc.RootElement.GetProperty("success").GetBoolean())
            {
                if (doc.RootElement.TryGetProperty("session_token", out var tok)) SessionToken = tok.GetString();
                return doc;
            }
            var detail = doc.RootElement.TryGetProperty("detail", out var d) ? d.GetString() : doc.RootElement.TryGetProperty("message", out var m) ? m.GetString() : body;
            throw new EllenAuthException($"Login failed: {detail}");
        }

        // Simple check if HWID/IP is blacklisted
        public async Task<bool> CheckBlacklistAsync(string hwid = null)
        {
            if (string.IsNullOrWhiteSpace(hwid)) hwid = GetHWID();
            var url = $"{apiUrl}/api/v1/{name}/check-blacklist";
            var payload = new { hwid = hwid, ownerid = ownerid };
            var json = JsonSerializer.Serialize(payload);
            var res = await http.PostAsync(url, new StringContent(json, Encoding.UTF8, "application/json"));
            var body = await res.Content.ReadAsStringAsync();
            using (var doc = JsonDocument.Parse(body))
            {
                // success = not blacklisted, so CheckBlacklist returns true if blacklisted
                if (doc.RootElement.TryGetProperty("data", out var data) && data.TryGetProperty("blacklisted", out var bl))
                    return bl.GetBoolean();
                return false;
            }
        }
    }
}
