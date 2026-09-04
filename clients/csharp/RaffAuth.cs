/*
 * RAFF AUTH - C# Client SDK
 * Supports: Windows EXE, Class Library (DLL), ASP.NET / Web
 * Target: .NET 6+ / .NET Framework 4.7.2+
 * Dependencies: Newtonsoft.Json (or System.Text.Json)
 * 
 * Usage:
 *   var auth = new RaffAuth("MyApp", "secret_here", "1.0", "http://localhost:8000");
 *   await auth.Init();
 *   await auth.License("RAFF-XXXX-XXXX-XXXX-XXXX");
 */

using System;
using System.Net.Http;
using System.Text;
using System.Text.Json;
using System.Threading.Tasks;
using System.Security.Cryptography;

namespace RaffAuthSDK
{
    public class RaffAuthException : Exception
    {
        public RaffAuthException(string msg) : base(msg) {}
    }

    public class RaffAuth
    {
        private readonly string appName;
        private readonly string secret;
        private readonly string version;
        private readonly string apiUrl;
        private readonly HttpClient http;
        public string SessionToken { get; private set; }
        public bool Initialized { get; private set; }

        public RaffAuth(string appName, string secret, string version = "1.0", string apiUrl = "http://localhost:8000")
        {
            this.appName = appName;
            this.secret = secret;
            this.version = version;
            this.apiUrl = apiUrl.TrimEnd('/');
            this.http = new HttpClient();
            if (!string.IsNullOrEmpty(secret))
                http.DefaultRequestHeaders.Add("X-App-Secret", secret);
        }

        public static string GetHWID()
        {
            // Simple HWID: MachineName + Processor + MAC-like
            string raw = Environment.MachineName + Environment.ProcessorCount + Environment.UserName;
            using var sha = SHA256.Create();
            var hash = sha.ComputeHash(Encoding.UTF8.GetBytes(raw));
            return BitConverter.ToString(hash).Replace("-", "").Substring(0, 32).ToLower();
        }

        public async Task<bool> Init()
        {
            var url = $"{apiUrl}/api/v1/{appName}/init";
            var payload = new { version = version, secret = secret };
            var json = JsonSerializer.Serialize(payload);
            var res = await http.PostAsync(url, new StringContent(json, Encoding.UTF8, "application/json"));
            var body = await res.Content.ReadAsStringAsync();
            using var doc = JsonDocument.Parse(body);
            if (res.IsSuccessStatusCode && doc.RootElement.GetProperty("success").GetBoolean())
            {
                Initialized = true;
                return true;
            }
            var msg = doc.RootElement.TryGetProperty("message", out var m) ? m.GetString() : body;
            throw new RaffAuthException($"Init failed: {msg}");
        }

        public async Task<JsonDocument> License(string key, string hwid = null)
        {
            hwid ??= GetHWID();
            var url = $"{apiUrl}/api/v1/{appName}/license";
            var payload = new { key = key, hwid = hwid, version = version };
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
            var detail = doc.RootElement.TryGetProperty("detail", out var d) ? d.GetString() : doc.RootElement.TryGetProperty("message", out var m) ? m.GetString() : body;
            throw new RaffAuthException($"License failed: {detail}");
        }

        public async Task<JsonDocument> Login(string username, string password, string hwid = null)
        {
            hwid ??= GetHWID();
            var url = $"{apiUrl}/api/v1/{appName}/login";
            var payload = new { username = username, password = password, hwid = hwid };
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
            throw new RaffAuthException($"Login failed: {body}");
        }

        public async Task<JsonDocument> Register(string username, string password, string key, string hwid = null)
        {
            hwid ??= GetHWID();
            var url = $"{apiUrl}/api/v1/{appName}/register";
            var payload = new { username = username, password = password, key = key, hwid = hwid };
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
            throw new RaffAuthException($"Register failed: {body}");
        }

        public async Task<string> Var(string varId)
        {
            var url = $"{apiUrl}/api/v1/{appName}/var";
            var payload = new { var_id = varId, session_token = SessionToken };
            var json = JsonSerializer.Serialize(payload);
            var res = await http.PostAsync(url, new StringContent(json, Encoding.UTF8, "application/json"));
            var body = await res.Content.ReadAsStringAsync();
            var doc = JsonDocument.Parse(body);
            if (res.IsSuccessStatusCode && doc.RootElement.GetProperty("success").GetBoolean())
                return doc.RootElement.GetProperty("data").GetProperty("value").GetString();
            throw new RaffAuthException($"Var fetch failed: {body}");
        }

        public async Task<bool> ValidateSession()
        {
            if (string.IsNullOrEmpty(SessionToken)) return false;
            var url = $"{apiUrl}/api/v1/{appName}/session/validate";
            var payload = new { session_token = SessionToken };
            var json = JsonSerializer.Serialize(payload);
            var res = await http.PostAsync(url, new StringContent(json, Encoding.UTF8, "application/json"));
            var body = await res.Content.ReadAsStringAsync();
            var doc = JsonDocument.Parse(body);
            return res.IsSuccessStatusCode && doc.RootElement.GetProperty("success").GetBoolean();
        }
    }
}
