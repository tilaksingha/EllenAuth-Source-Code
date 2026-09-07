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

                return dict;
            }

            string detail = ExtractString(dict, "detail") ?? ExtractString(dict, "message") ?? body;
            throw new EllenAuthException($"License failed: {detail}");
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
