// ELLEN AUTH — Seller & Web API helpers (live 2026-09: http://fi16.bot-hosting.cloud:26139)
// This file shows how to use Seller (seller_key) and Web (Bearer token) endpoints from C#.
// Customer SDK is EllenAuth.cs (init/license/login/register/... + chat/vars/files). This file adds:
//  - SellerClient: manage apps/keys/subs/vars/blacklist/sessions via X-Seller-Key + X-App-Name
//  - WebClient: dashboard flows via Authorization: Bearer <web_token> (signup/signin/me/apps/keys/users/vars)
// Live routes verified via /debug/routes 2026-09. All require live API URL http://fi16.bot-hosting.cloud:26139
using System;
using System.Collections.Generic;
using System.Net.Http;
using System.Text;
using System.Threading.Tasks;
using System.Web.Script.Serialization;

namespace EllenAuth
{
    // ---------- Seller API — authenticated via X-Seller-Key (per-app) ----------
    // Example: var seller = new SellerClient("http://fi16.bot-hosting.cloud:26139", sellerKey: "seller_...", appName: "raff2");
    //          var apps = await seller.ListAppsAsync();
    // See api/routes/seller.py for full spec. Seller key is per-app seller_key from dashboard or /seller/apps.
    public class SellerClient
    {
        private readonly string apiUrl;
        private readonly string sellerKey;
        private readonly string appName;
        private readonly HttpClient http;
        private readonly JavaScriptSerializer json = new JavaScriptSerializer { MaxJsonLength = int.MaxValue };

        public SellerClient(string apiUrl, string sellerKey, string appName)
        {
            this.apiUrl = apiUrl.TrimEnd('/');
            this.sellerKey = sellerKey;
            this.appName = appName;
            this.http = new HttpClient(new HttpClientHandler { UseProxy = false }) { Timeout = TimeSpan.FromSeconds(15) };
        }
        private void AddHeaders(HttpRequestMessage req)
        {
            req.Headers.TryAddWithoutValidation("X-Seller-Key", sellerKey);
            if (!string.IsNullOrWhiteSpace(appName)) req.Headers.TryAddWithoutValidation("X-App-Name", appName);
        }
        private async Task<T> SendAsync<T>(string path, object payload, bool isGet = false)
        {
            var url = $"{apiUrl}{path}";
            HttpResponseMessage res;
            if (isGet)
            {
                var req = new HttpRequestMessage(HttpMethod.Get, url); AddHeaders(req);
                res = await http.SendAsync(req);
            }
            else
            {
                var body = json.Serialize(payload ?? new Dictionary<string, object>());
                var req = new HttpRequestMessage(HttpMethod.Post, url) { Content = new StringContent(body, Encoding.UTF8, "application/json") }; AddHeaders(req);
                res = await http.SendAsync(req);
            }
            var txt = await res.Content.ReadAsStringAsync();
            if (!res.IsSuccessStatusCode) throw new EllenAuthException($"{path} failed {res.StatusCode}: {txt}");
            try { return json.Deserialize<T>(txt); } catch { return default(T); }
        }

        // Apps
        public Task<List<object>> ListAppsAsync() => SendAsync<List<object>>("/api/v1/seller/apps", null, true);
        public Task<object> CreateAppWithOwnerAsync(string name, string discordOwnerId, string version = "1.0") =>
            SendAsync<object>($"/api/v1/seller/apps/create-with-owner?owner_id={Uri.EscapeDataString(discordOwnerId)}", new Dictionary<string, object> { ["name"] = name, ["version"] = version });

        // Keys
        public Task<List<Dictionary<string, object>>> CreateKeysAsync(int amount, int level = 0, int durationDays = 30, string subscription = null) =>
            SendAsync<List<Dictionary<string, object>>>("/api/v1/seller/keys/create", new Dictionary<string, object> { ["amount"] = amount, ["level"] = level, ["duration_days"] = durationDays, ["subscription"] = subscription });
        public Task<List<object>> ListKeysAsync(string status = null, int limit = 50) =>
            SendAsync<List<object>>($"/api/v1/seller/keys?status={status}&limit={limit}", null, true);
        public Task<object> BanKeyAsync(string key) => SendAsync<object>("/api/v1/seller/keys/ban", new Dictionary<string, object> { ["key"] = key });
        public Task<object> UnbanKeyAsync(string key) => SendAsync<object>("/api/v1/seller/keys/unban", new Dictionary<string, object> { ["key"] = key });
        public Task<object> PauseKeyAsync(string key) => SendAsync<object>("/api/v1/seller/keys/pause", new Dictionary<string, object> { ["key"] = key });
        public Task<object> DeleteKeyAsync(string key) => SendAsync<object>("/api/v1/seller/keys/delete", new Dictionary<string, object> { ["key"] = key });
        public Task<object> ResetHwidAsync(string key) => SendAsync<object>("/api/v1/seller/keys/reset-hwid", new Dictionary<string, object> { ["key"] = key });

        // Subs
        public Task<object> CreateSubAsync(string name, int level) => SendAsync<object>("/api/v1/seller/subscriptions/create", new Dictionary<string, object> { ["name"] = name, ["level"] = level });
        public Task<List<object>> ListSubsAsync() => SendAsync<List<object>>("/api/v1/seller/subscriptions", null, true);
        public Task<object> DeleteSubAsync(string name) => SendAsync<object>("/api/v1/seller/subscriptions/delete", new Dictionary<string, object> { ["name"] = name });

        // Stats / Vars / Blacklist / Sessions
        public Task<object> StatsAsync() => SendAsync<object>("/api/v1/seller/stats", null, true);
        public Task<object> SetVarAsync(string varId, string value, bool authed = false) => SendAsync<object>("/api/v1/seller/vars/set", new Dictionary<string, object> { ["var_id"] = varId, ["value"] = value, ["authed"] = authed });
        public Task<List<object>> ListVarsAsync() => SendAsync<List<object>>("/api/v1/seller/vars", null, true);
        public Task<object> DeleteVarAsync(string varId) => SendAsync<object>("/api/v1/seller/vars/delete", new Dictionary<string, object> { ["var_id"] = varId });
        public Task<object> AddBlacklistAsync(string hwid, string ip, string reason = null) => SendAsync<object>("/api/v1/seller/blacklist/add", new Dictionary<string, object> { ["hwid"] = hwid, ["ip"] = ip, ["reason"] = reason });
        public Task<List<object>> ListSessionsAsync(int limit = 50) => SendAsync<List<object>>($"/api/v1/seller/sessions?limit={limit}", null, true);
    }

    // ---------- Web API — authenticated via Authorization: Bearer <web_token> ----------
    // Flow: Signup -> Signin -> Me -> Apps/Keys/Users/Vars. Mirrors Website_Source dashboard (api/routes/web_auth.py).
    // Example: var web = new WebClient("http://fi16.bot-hosting.cloud:26139");
    //          var signup = await web.SignupAsync(email, password, questions, answers, securityCode);
    //          var signin = await web.SigninAsync(email, password); // returns token
    //          web.SetToken(signin["token"].ToString());
    public class WebClient
    {
        private readonly string apiUrl;
        private readonly HttpClient http;
        private readonly JavaScriptSerializer json = new JavaScriptSerializer { MaxJsonLength = int.MaxValue };
        public string Token { get; private set; }

        public WebClient(string apiUrl, string token = null)
        {
            this.apiUrl = apiUrl.TrimEnd('/');
            this.Token = token;
            this.http = new HttpClient(new HttpClientHandler { UseProxy = false }) { Timeout = TimeSpan.FromSeconds(15) };
        }
        public void SetToken(string token) => Token = token;
        private void AddAuth(HttpRequestMessage req)
        {
            if (!string.IsNullOrWhiteSpace(Token))
            {
                req.Headers.TryAddWithoutValidation("Authorization", Token.StartsWith("Bearer ") ? Token : $"Bearer {Token}");
                req.Headers.TryAddWithoutValidation("X-Web-Token", Token);
            }
        }
        private async Task<Dictionary<string, object>> PostAsync(string path, object payload)
        {
            var url = $"{apiUrl}{path}";
            var body = json.Serialize(payload ?? new Dictionary<string, object>());
            var req = new HttpRequestMessage(HttpMethod.Post, url) { Content = new StringContent(body, Encoding.UTF8, "application/json") }; AddAuth(req);
            var res = await http.SendAsync(req);
            var txt = await res.Content.ReadAsStringAsync();
            var dict = json.Deserialize<Dictionary<string, object>>(txt);
            if (!res.IsSuccessStatusCode) throw new EllenAuthException($"{path} {res.StatusCode}: {dict?["detail"] ?? dict?["message"] ?? txt}");
            return dict;
        }
        private async Task<Dictionary<string, object>> GetAsync(string path)
        {
            var url = $"{apiUrl}{path}";
            var req = new HttpRequestMessage(HttpMethod.Get, url); AddAuth(req);
            var res = await http.SendAsync(req);
            var txt = await res.Content.ReadAsStringAsync();
            var dict = json.Deserialize<Dictionary<string, object>>(txt);
            if (!res.IsSuccessStatusCode) throw new EllenAuthException($"{path} {res.StatusCode}: {txt}");
            return dict;
        }

        // Auth
        public Task<Dictionary<string, object>> SignupAsync(string email, string password, List<string> questions, List<string> answers, string securityCode) =>
            PostAsync("/api/web/signup", new Dictionary<string, object> { ["email"] = email, ["password"] = password, ["questions"] = questions, ["answers"] = answers, ["security_code"] = securityCode });
        public async Task<Dictionary<string, object>> SigninAsync(string email, string password)
        {
            var d = await PostAsync("/api/web/signin", new Dictionary<string, object> { ["email"] = email, ["password"] = password });
            if (d != null && d.TryGetValue("token", out var t) && t != null) Token = t.ToString();
            return d;
        }
        public Task<Dictionary<string, object>> MeAsync() => GetAsync("/api/web/me");
        public Task<Dictionary<string, object>> ConnectDiscordAsync(string usernameOrEmail, string password, string securityCode, string discordId) =>
            PostAsync("/api/web/connect", new Dictionary<string, object> { ["username"] = usernameOrEmail, ["password"] = password, ["security_code"] = securityCode, ["discord_id"] = discordId });

        // Apps / Subs / Keys / Users / Vars — all paginated (page/pageSize)
        public Task<Dictionary<string, object>> ListAppsAsync(int page = 1, int pageSize = 15) => GetAsync($"/api/web/apps?page={page}&pageSize={pageSize}");
        public Task<Dictionary<string, object>> CreateAppAsync(string name, string version = "1.0") => PostAsync("/api/web/apps/create", new Dictionary<string, object> { ["name"] = name, ["version"] = version });
        public Task<Dictionary<string, object>> UpdateAppVersionAsync(string appName, string version) => PostAsync("/api/web/apps/version", new Dictionary<string, object> { ["app_name"] = appName, ["version"] = version });
        public Task<Dictionary<string, object>> ListSubsAsync() => GetAsync("/api/web/subs");
        public Task<Dictionary<string, object>> CreateSubAsync(string name, int level) => PostAsync("/api/web/subs/create", new Dictionary<string, object> { ["name"] = name, ["level"] = level });
        public Task<Dictionary<string, object>> CreateKeysAsync(string appName, int amount, string subscription = "default", string expiresAt = null, string customSuffix = null)
        {
            var p = new Dictionary<string, object> { ["app_name"] = appName, ["amount"] = amount, ["subscription"] = subscription };
            if (expiresAt != null) p["expires_at"] = expiresAt; // null = lifetime, ISO or "0"
            if (!string.IsNullOrWhiteSpace(customSuffix)) p["custom_suffix"] = customSuffix;
            return PostAsync("/api/web/keys/create", p);
        }
        public Task<Dictionary<string, object>> ListKeysAsync(string appName, int page = 1) => GetAsync($"/api/web/keys?app_name={Uri.EscapeDataString(appName)}&page={page}");
        public Task<Dictionary<string, object>> ListUsersAsync(string appName, int page = 1) => GetAsync($"/api/web/users?app_name={Uri.EscapeDataString(appName)}&page={page}");
        public Task<Dictionary<string, object>> CreateUserAsync(string appName, string username, string password, string subscription = "default", string expiresAt = null) =>
            PostAsync("/api/web/users/create", new Dictionary<string, object> { ["app_name"] = appName, ["username"] = username, ["password"] = password, ["subscription"] = subscription, ["expires_at"] = expiresAt });
        public Task<Dictionary<string, object>> SetVarAsync(string appName, string varId, string value, bool authed = false) =>
            PostAsync("/api/web/vars/set", new Dictionary<string, object> { ["app_name"] = appName, ["var_id"] = varId, ["value"] = value, ["authed"] = authed });
        public Task<Dictionary<string, object>> ListVarsAsync(string appName) => GetAsync($"/api/web/vars?app_name={Uri.EscapeDataString(appName)}");

        // Security (2FA / passkeys / words) — mirrors api/routes/security.py
        public Task<Dictionary<string, object>> SecurityStatusAsync() => GetAsync("/api/web/security/status");
        public Task<Dictionary<string, object>> Setup2FAAsync() => PostAsync("/api/web/security/2fa/setup", new Dictionary<string, object>());
        public Task<Dictionary<string, object>> Verify2FAAsync(string code) => PostAsync("/api/web/security/2fa/verify", new Dictionary<string, object> { ["code"] = code });
        public Task<Dictionary<string, object>> GenerateWordsAsync() => PostAsync("/api/web/security/words/generate", new Dictionary<string, object>());
        public Task<Dictionary<string, object>> VerifyWordsAsync(Dictionary<string, object> answers) => PostAsync("/api/web/security/words/verify", new Dictionary<string, object> { ["answers"] = answers });

        // Owner (requires owner token)
        public Task<Dictionary<string, object>> OwnerCheckAsync() => GetAsync("/api/owner/check");
        public Task<Dictionary<string, object>> OwnerStatsAsync() => GetAsync("/api/owner/stats");
    }
}
