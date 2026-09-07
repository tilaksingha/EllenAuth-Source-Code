using System;
using System.Collections.Generic;
using System.Net.Http;
using System.Text;
using System.Threading.Tasks;
using System.Security.Cryptography;
using System.Security.Principal;
using System.Web.Script.Serialization;

namespace EllenAuth
{
    public class EllenAuthException : Exception
    {
        public EllenAuthException(string msg) : base(msg) { }
    }

    /// <summary>
    /// ELLEN AUTH — Simple WinForms SDK (.NET Framework 4.8)
    /// Hardcoded example: raff2 / TOUPPMTMC6 / 2.5
    /// HWID = WindowsIdentity.GetCurrent().User.Value (SID)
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
        private readonly JavaScriptSerializer json;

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
            this.http.Timeout = TimeSpan.FromSeconds(15);
            this.json = new JavaScriptSerializer();
            if (!string.IsNullOrEmpty(secret))
                http.DefaultRequestHeaders.Add("X-App-Secret", secret);
            if (!string.IsNullOrEmpty(ownerid))
                http.DefaultRequestHeaders.Add("X-Owner-Id", ownerid);
        }

        public static string GetHWID()
        {
            // Matches KeyAuth.cs / Default EllenAuth.cs: SID S-1-5-21-...
            try
            {
                var sid = WindowsIdentity.GetCurrent()?.User?.Value;
                if (!string.IsNullOrEmpty(sid))
                    return sid;
            }
            catch { }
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
            var payload = new Dictionary<string, object>
            {
                ["version"] = version,
                ["secret"] = secret,
                ["ownerid"] = ownerid
            };
            var bodyJson = json.Serialize(payload);
            var res = await http.PostAsync(url, new StringContent(bodyJson, Encoding.UTF8, "application/json"));
            var body = await res.Content.ReadAsStringAsync();

            Dictionary<string, object> dict = null;
            try { dict = json.Deserialize<Dictionary<string, object>>(body); } catch { }

            if (res.IsSuccessStatusCode)
            {
                bool success = ExtractBool(dict, body, "success");
                if (success)
                {
                    Initialized = true;
                    return true;
                }
            }

            string msg = ExtractString(dict, "message") ?? ExtractString(dict, "detail") ?? body;
            throw new EllenAuthException($"Init failed: {msg}");
        }

        public async Task<Dictionary<string, object>> LicenseAsync(string key, string hwid = null)
        {
            if (string.IsNullOrWhiteSpace(hwid))
                hwid = GetHWID();

            var url = $"{apiUrl}/api/v1/{name}/license";
            var payload = new Dictionary<string, object>
            {
                ["key"] = key,
                ["hwid"] = hwid,
                ["version"] = version,
                ["ownerid"] = ownerid
            };
            var bodyJson = json.Serialize(payload);
            var res = await http.PostAsync(url, new StringContent(bodyJson, Encoding.UTF8, "application/json"));
            var body = await res.Content.ReadAsStringAsync();

            Dictionary<string, object> dict = null;
            try { dict = json.Deserialize<Dictionary<string, object>>(body); } catch { }

            bool success = ExtractBool(dict, body, "success");
            if (res.IsSuccessStatusCode && success)
            {
                object tok;
                if (dict != null && dict.TryGetValue("session_token", out tok) && tok != null)
                    SessionToken = tok.ToString();
                else if (dict != null && dict.TryGetValue("sessionToken", out tok) && tok != null)
                    SessionToken = tok.ToString();
                // store expiry for expirydaysleft parity
                try
                {
                    if (dict != null && dict.TryGetValue("info", out var inf) && inf is Dictionary<string, object> d && d.TryGetValue("expires_at", out var exp) && exp != null)
                    {
                        if (DateTime.TryParse(exp.ToString(), out var dt)) { Expiry = dt; user_data.subscriptions = new System.Collections.Generic.List<Data> { new Data { subscription = d.TryGetValue("subscription", out var s) ? s?.ToString() : "default", expiry = ((DateTimeOffset)dt).ToUnixTimeSeconds().ToString() } }; }
                    }
                } catch { }
                return dict;
            }

            string detail = ExtractString(dict, "detail") ?? ExtractString(dict, "message") ?? body;
            throw new EllenAuthException($"License failed: {detail}");
        }

        public DateTime? Expiry { get; private set; }
        public app_data_class app_data = new app_data_class();
        public user_data_class user_data = new user_data_class();
        public class app_data_class { public string numUsers { get; set; } public string numOnlineUsers { get; set; } public string numKeys { get; set; } public string version { get; set; } }
        public class user_data_class { public string username { get; set; } public string hwid { get; set; } public System.Collections.Generic.List<Data> subscriptions { get; set; } = new System.Collections.Generic.List<Data>(); }
        public class Data { public string subscription { get; set; } public string expiry { get; set; } }

        private void EnsureInit() { if (!Initialized) throw new EllenAuthException("Call InitAsync first"); }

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
            var payload = new Dictionary<string, object> { ["var"] = var, ["data"] = data, ["session_token"] = SessionToken, ["ownerid"] = ownerid };
            var bodyJson = json.Serialize(payload);
            var res = await http.PostAsync(url, new StringContent(bodyJson, Encoding.UTF8, "application/json"));
            var body = await res.Content.ReadAsStringAsync();
            var dict = json.Deserialize<Dictionary<string, object>>(body);
            if (res.IsSuccessStatusCode && ExtractBool(dict, body, "success")) return true;
            throw new EllenAuthException($"setvar failed: {ExtractString(dict, "message") ?? body}");
        }

        public async Task<string> getvar(string var)
        {
            EnsureInit();
            if (string.IsNullOrEmpty(SessionToken)) throw new EllenAuthException("Not logged in");
            var url = $"{apiUrl}/api/v1/{name}/getvar";
            var payload = new Dictionary<string, object> { ["var"] = var, ["session_token"] = SessionToken, ["ownerid"] = ownerid };
            var bodyJson = json.Serialize(payload);
            var res = await http.PostAsync(url, new StringContent(bodyJson, Encoding.UTF8, "application/json"));
            var body = await res.Content.ReadAsStringAsync();
            var dict = json.Deserialize<Dictionary<string, object>>(body);
            if (res.IsSuccessStatusCode && ExtractBool(dict, body, "success"))
            {
                object resp;
                if (dict.TryGetValue("response", out resp) && resp != null) return resp.ToString();
                if (dict.TryGetValue("message", out resp) && resp != null) return resp.ToString();
            }
            throw new EllenAuthException($"getvar failed: {ExtractString(dict, "message") ?? body}");
        }

        public async Task fetchStats()
        {
            EnsureInit();
            var url = $"{apiUrl}/api/v1/{name}/fetchStats";
            var payload = new Dictionary<string, object> { ["ownerid"] = ownerid, ["secret"] = secret };
            var bodyJson = json.Serialize(payload);
            var res = await http.PostAsync(url, new StringContent(bodyJson, Encoding.UTF8, "application/json"));
            var body = await res.Content.ReadAsStringAsync();
            var dict = json.Deserialize<Dictionary<string, object>>(body);
            if (res.IsSuccessStatusCode && ExtractBool(dict, body, "success"))
            {
                object appinfo;
                if (dict.TryGetValue("appinfo", out appinfo) && appinfo is Dictionary<string, object> d)
                {
                    object v;
                    if (d.TryGetValue("numUsers", out v)) app_data.numUsers = v?.ToString();
                    if (d.TryGetValue("numOnlineUsers", out v)) app_data.numOnlineUsers = v?.ToString();
                    if (d.TryGetValue("numKeys", out v)) app_data.numKeys = v?.ToString();
                    if (d.TryGetValue("version", out v)) app_data.version = v?.ToString();
                }
                return;
            }
            throw new EllenAuthException($"fetchStats failed: {ExtractString(dict, "message") ?? body}");
        }

        public async Task<bool> ValidateAsync()
        {
            if (string.IsNullOrEmpty(SessionToken)) return false;
            var url = $"{apiUrl}/api/v1/{name}/session/validate";
            var payload = new Dictionary<string, object>
            {
                ["session_token"] = SessionToken,
                ["ownerid"] = ownerid
            };
            var bodyJson = json.Serialize(payload);
            var res = await http.PostAsync(url, new StringContent(bodyJson, Encoding.UTF8, "application/json"));
            var body = await res.Content.ReadAsStringAsync();
            try
            {
                var dict = json.Deserialize<Dictionary<string, object>>(body);
                return res.IsSuccessStatusCode && ExtractBool(dict, body, "success");
            }
            catch { return false; }
        }

        // Register via license key (3 fields: username, password, key) — per spec hwid_lock true by default, subscription optional (default 'default' level 1)
        public async Task<Dictionary<string, object>> RegisterAsync(string username, string password, string key, string hwid = null, string subscription = null)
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
            var bodyJson = json.Serialize(payload);
            var res = await http.PostAsync(url, new StringContent(bodyJson, Encoding.UTF8, "application/json"));
            var body = await res.Content.ReadAsStringAsync();
            Dictionary<string, object> dict = null;
            try { dict = json.Deserialize<Dictionary<string, object>>(body); } catch { }
            bool success = ExtractBool(dict, body, "success");
            if (res.IsSuccessStatusCode && success)
            {
                object tok;
                if (dict != null && dict.TryGetValue("session_token", out tok) && tok != null)
                    SessionToken = tok.ToString();
                try
                {
                    if (dict != null && dict.TryGetValue("info", out var inf) && inf is Dictionary<string, object> d && d.TryGetValue("expires_at", out var exp) && exp != null)
                    {
                        if (DateTime.TryParse(exp.ToString(), out var dt)) Expiry = dt;
                    }
                    else if (dict != null && dict.TryGetValue("expires_at", out var exp2) && exp2 != null)
                    {
                        if (DateTime.TryParse(exp2.ToString(), out var dt2)) Expiry = dt2;
                    }
                } catch { }
                return dict;
            }
            string detail = ExtractString(dict, "detail") ?? ExtractString(dict, "message") ?? body;
            throw new EllenAuthException($"Register failed: {detail}");
        }

        public async Task<Dictionary<string, object>> LoginAsync(string username, string password, string hwid = null)
        {
            if (string.IsNullOrWhiteSpace(hwid)) hwid = GetHWID();
            var url = $"{apiUrl}/api/v1/{name}/login";
            var payload = new Dictionary<string, object>
            {
                ["username"] = username,
                ["pass"] = password,
                ["hwid"] = hwid,
                ["ownerid"] = ownerid
            };
            var bodyJson = json.Serialize(payload);
            var res = await http.PostAsync(url, new StringContent(bodyJson, Encoding.UTF8, "application/json"));
            var body = await res.Content.ReadAsStringAsync();
            Dictionary<string, object> dict = null;
            try { dict = json.Deserialize<Dictionary<string, object>>(body); } catch { }
            bool success = ExtractBool(dict, body, "success");
            if (res.IsSuccessStatusCode && success)
            {
                object tok;
                if (dict != null && dict.TryGetValue("session_token", out tok) && tok != null)
                    SessionToken = tok.ToString();
                try
                {
                    if (dict != null && dict.TryGetValue("info", out var inf) && inf is Dictionary<string, object> d && d.TryGetValue("expires_at", out var exp) && exp != null)
                    {
                        if (DateTime.TryParse(exp.ToString(), out var dt)) Expiry = dt;
                    }
                } catch { }
                return dict;
            }
            string detail = ExtractString(dict, "detail") ?? ExtractString(dict, "message") ?? body;
            throw new EllenAuthException($"Login failed: {detail}");
        }

        // helpers: tolerant extractors for Dictionary<string,object> + fallback raw body scan
        private static bool ExtractBool(Dictionary<string, object> dict, string raw, string key)
        {
            if (dict != null && dict.TryGetValue(key, out var v) && v != null)
            {
                if (v is bool b) return b;
                if (bool.TryParse(v.ToString(), out var pb)) return pb;
                // JavaScriptSerializer may deserialize numbers
                if (v.ToString() == "1") return true;
                if (v.ToString() == "0") return false;
            }
            // fallback: raw contains "\"success\":true"
            if (!string.IsNullOrEmpty(raw) && raw.Contains($"\"{key}\":true"))
                return true;
            return false;
        }

        private static string ExtractString(Dictionary<string, object> dict, string key)
        {
            if (dict != null && dict.TryGetValue(key, out var v) && v != null)
                return v.ToString();
            return null;
        }
    }
}
