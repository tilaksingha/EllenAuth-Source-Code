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
                // store expiry for expirydaysleft parity
                try
                {
                    if (doc.RootElement.TryGetProperty("info", out var inf) && inf.TryGetProperty("expires_at", out var exp) && exp.ValueKind != JsonValueKind.Null && exp.ValueKind != JsonValueKind.Undefined)
                    {
                        if (DateTime.TryParse(exp.GetString(), out var dt)) { Expiry = dt; user_data.subscriptions = new System.Collections.Generic.List<Data> { new Data { subscription = inf.TryGetProperty("subscription", out var s) ? s.GetString() : "default", expiry = ((DateTimeOffset)dt).ToUnixTimeSeconds().ToString() } }; }
                    }
                } catch { }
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
                try
                {
                    if (doc.RootElement.TryGetProperty("info", out var inf2) && inf2.TryGetProperty("expires_at", out var exp2) && exp2.ValueKind != JsonValueKind.Null)
                    {
                        if (DateTime.TryParse(exp2.GetString(), out var dt2)) { Expiry = dt2; }
                    }
                    else if (doc.RootElement.TryGetProperty("expires_at", out var exp3) && exp3.ValueKind != JsonValueKind.Null)
                    {
                        if (DateTime.TryParse(exp3.GetString(), out var dt3)) Expiry = dt3;
                    }
                } catch { }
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
                try
                {
                    if (doc.RootElement.TryGetProperty("info", out var inf3) && inf3.TryGetProperty("expires_at", out var exp4) && exp4.ValueKind != JsonValueKind.Null)
                    {
                        if (DateTime.TryParse(exp4.GetString(), out var dt4)) Expiry = dt4;
                    }
                } catch { }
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

        // ============ Parity with KeyAuth: expirydaysleft / setvar / getvar / fetchStats ============
        public DateTime? Expiry { get; private set; }
        public app_data_class app_data = new app_data_class();
        public user_data_class user_data = new user_data_class();

        public class app_data_class
        {
            public string numUsers { get; set; }
            public string numOnlineUsers { get; set; }
            public string numKeys { get; set; }
            public string version { get; set; }
        }
        public class user_data_class
        {
            public string username { get; set; }
            public string hwid { get; set; }
            public List<Data> subscriptions { get; set; } = new List<Data>();
        }
        public class Data
        {
            public string subscription { get; set; }
            public string expiry { get; set; }
        }

        private void EnsureInit()
        {
            if (!Initialized) throw new EllenAuthException("Call InitAsync first");
        }

        /// <summary>
        /// Parity: KeyAuth expirydaysleft — converts expiry to days/months/hours
        /// For EllenAuth single subscription, subscription index 0 uses stored Expiry.
        /// </summary>
        public string expirydaysleft(string type, int subscription = 0)
        {
            EnsureInit();
            DateTime? expiry = Expiry;
            if (user_data?.subscriptions != null && subscription >= 0 && subscription < user_data.subscriptions.Count)
            {
                if (long.TryParse(user_data.subscriptions[subscription].expiry, out var unix))
                    expiry = DateTimeOffset.FromUnixTimeSeconds(unix).LocalDateTime;
            }
            if (expiry == null) return "0";
            TimeSpan diff = expiry.Value.ToLocalTime() - DateTime.Now;
            switch (type.ToLower())
            {
                case "months": return ((int)(diff.TotalDays / 30)).ToString();
                case "days": return ((int)diff.TotalDays).ToString();
                case "hours": return ((int)diff.TotalHours).ToString();
                default: return ((int)diff.TotalDays).ToString();
            }
        }

        public async Task<bool> setvar(string var, string data)
        {
            EnsureInit();
            if (string.IsNullOrEmpty(SessionToken)) throw new EllenAuthException("Not logged in");
            var url = $"{apiUrl}/api/v1/{name}/setvar";
            var payload = new { var = var, data = data, session_token = SessionToken, ownerid = ownerid };
            var json = JsonSerializer.Serialize(payload);
            var res = await http.PostAsync(url, new StringContent(json, Encoding.UTF8, "application/json"));
            var body = await res.Content.ReadAsStringAsync();
            using (var doc = JsonDocument.Parse(body))
            {
                if (res.IsSuccessStatusCode && doc.RootElement.GetProperty("success").GetBoolean()) return true;
                var msg = doc.RootElement.TryGetProperty("message", out var m) ? m.GetString() : body;
                throw new EllenAuthException($"setvar failed: {msg}");
            }
        }

        public async Task<string> getvar(string var)
        {
            EnsureInit();
            if (string.IsNullOrEmpty(SessionToken)) throw new EllenAuthException("Not logged in");
            var url = $"{apiUrl}/api/v1/{name}/getvar";
            var payload = new { var = var, session_token = SessionToken, ownerid = ownerid };
            var json = JsonSerializer.Serialize(payload);
            var res = await http.PostAsync(url, new StringContent(json, Encoding.UTF8, "application/json"));
            var body = await res.Content.ReadAsStringAsync();
            using (var doc = JsonDocument.Parse(body))
            {
                if (res.IsSuccessStatusCode && doc.RootElement.GetProperty("success").GetBoolean())
                    return doc.RootElement.GetProperty("response").GetString() ?? doc.RootElement.GetProperty("message").GetString();
                var msg = doc.RootElement.TryGetProperty("message", out var m) ? m.GetString() : body;
                throw new EllenAuthException($"getvar failed: {msg}");
            }
        }

        public async Task fetchStats()
        {
            EnsureInit();
            var url = $"{apiUrl}/api/v1/{name}/fetchStats";
            var payload = new { ownerid = ownerid, secret = secret };
            var json = JsonSerializer.Serialize(payload);
            var res = await http.PostAsync(url, new StringContent(json, Encoding.UTF8, "application/json"));
            var body = await res.Content.ReadAsStringAsync();
            using (var doc = JsonDocument.Parse(body))
            {
                if (res.IsSuccessStatusCode && doc.RootElement.GetProperty("success").GetBoolean())
                {
                    var appinfo = doc.RootElement.GetProperty("appinfo");
                    app_data.numUsers = appinfo.TryGetProperty("numUsers", out var a) ? a.GetString() : "0";
                    app_data.numOnlineUsers = appinfo.TryGetProperty("numOnlineUsers", out var b) ? b.GetString() : "0";
                    app_data.numKeys = appinfo.TryGetProperty("numKeys", out var c) ? c.GetString() : "0";
                    app_data.version = appinfo.TryGetProperty("version", out var d) ? d.GetString() : version;
                    return;
                }
                var msg = doc.RootElement.TryGetProperty("message", out var m) ? m.GetString() : body;
                throw new EllenAuthException($"fetchStats failed: {msg}");
            }
        }
    }
}
