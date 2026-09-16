using System;
using System.Collections.Generic;
using System.Net.Http;
using System.Text;
using System.Threading.Tasks;
using System.Security.Cryptography;
using System.Security.Principal;
using System.Web.Script.Serialization;
using System.Diagnostics;
using System.IO;
using System.Reflection;

namespace EllenAuth
{
    public class EllenAuthException : Exception
    {
        public EllenAuthException(string msg) : base(msg) { }
    }

    /// <summary>
    /// ELLEN AUTH — Universal SDK (EXE / DLL / Web / APK)
    /// DLL by design: stateless HTTP, no file DB, no ExecutablePath/EntryAssembly, no HttpListener, no Environment.Exit in DLL.
    /// Mirrors KeyAuth api(name, ownerid, secret, version) but talks to ELLEN AUTH backend (default https://api.yourdomain.com).
    /// See Violet/KeyAuth.cs philosophy for why this survives injected DLL where many auths fail:
    ///   - No Application.ExecutablePath/GetEntryAssembly().Location -> uses Process.MainModule.FileName (host EXE) if needed
    ///   - No license.dat / config.json relative to exe -> session Token in memory static
    ///   - No Environment.Exit(0) in DLL -> throws EllenAuthException instead when IsLibraryMode = true
    ///   - No HttpListener (needs URLACL) -> pure HttpClient stateless
    ///   - HWID via WindowsIdentity.GetCurrent().User.Value works everywhere (DLL, EXE, service)
    ///   - Works on Web/APK because HWID has SHA256 fallback when SID unavailable, and HTTP is proxy via HttpClient
    /// Spec: new EllenAuth(name, ownerid, secret, version, api_url) | new api(name, ownerid, secret, version, api_url) (KeyAuth compat alias)
    /// Bootstrap for DLL injection:
    ///   public static readonly api Auth = new api("raff2","TOUPPMTMC6","501b3d87e2b03a5be7d44d80b6e5fdb46f4bd07f4bc3f1dbc35854019121757d","2.5");
    ///   static BootstrapRuntime(){ Auth.init(); Auth.check(); }   // stateless, works whether loaded via Main() or [UnmanagedCallersOnly] Load()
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
        // KeyAuth compat alias: sessionid == SessionToken
        public string sessionid => SessionToken;
        public bool Initialized { get; private set; }
        // DLL detection: true if loaded as library / injected (EntryAssembly == null) or explicitly set
        public static bool IsLibraryMode { get; set; } = DetectLibraryMode();
        // When true, error() throws instead of Environment.Exit(0) so host EXE (HD-Player.exe) not killed
        public static bool KillHostOnError { get; set; } = false;

        // For stricter KeyAuth parity: expose enckey/sessionid statics like KeyAuth.cs:136
        private static string enckey;
        private static string initSessionId;

        public EllenAuth(string name, string ownerid, string secret, string version = "1.0", string apiUrl = "http://fi16.bot-hosting.cloud:26139")
        {
            this.name = name;
            this.ownerid = ownerid;
            this.secret = secret;
            this.version = version;
            this.apiUrl = apiUrl.TrimEnd('/');
            this.http = new HttpClient(new HttpClientHandler { UseProxy = false });
            // Timeout for EXE/DLL/Web/APK — 15s balances Pterodactyl/Mongo latency vs UI responsiveness
            // If API offline, Form shows "init failed" after 15s but window stays (non-blocking)
            this.http.Timeout = TimeSpan.FromSeconds(15);
            this.json = new JavaScriptSerializer { MaxJsonLength = int.MaxValue };
            if (!string.IsNullOrEmpty(secret))
                try { http.DefaultRequestHeaders.Add("X-App-Secret", secret); } catch { }
            if (!string.IsNullOrEmpty(ownerid))
                try { http.DefaultRequestHeaders.Add("X-Owner-Id", ownerid); } catch { }

            // KeyAuth-style validation: ownerid 10 chars, secret 64 hex — but don't kill DLL host, just warn
            if (!string.IsNullOrEmpty(ownerid) && ownerid.Length != 10)
                System.Diagnostics.Debug.WriteLine($"[ELLEN AUTH] ownerid should be 10 chars (got {ownerid?.Length}) — still proceeding (DLL-safe)");
            if (!string.IsNullOrEmpty(secret) && secret.Length != 64)
                System.Diagnostics.Debug.WriteLine($"[ELLEN AUTH] secret should be 64 hex (got {secret?.Length}) — still proceeding");

            // Generate enckey iv like KeyAuth init(): Guid(16) + "-" + secret — stored for potential HMAC sig
            try { enckey = Guid.NewGuid().ToString().Substring(0, 16) + "-" + secret; } catch { enckey = secret; }
        }

        private static bool DetectLibraryMode()
        {
            try
            {
                // In injected DLL, GetEntryAssembly() is null or is host EXE, and our assembly != entry assembly
                var entry = Assembly.GetEntryAssembly();
                var self = typeof(EllenAuth).Assembly;
                if (entry == null) return true;
                if (entry.Location != self.Location && self.GetName().Name != entry.GetName().Name)
                {
                    // Could still be EXE referencing library — not strictly DLL mode, but treat as library if no Main()
                    // Safer: detect if our code is running inside DLL via DllImport context: check AppContext.BaseDirectory vs own dir
                    // For EXE, BaseDirectory == own dir; for DLL injected into HD-Player.exe, BaseDirectory == host dir
                    try
                    {
                        string baseDir = AppContext.BaseDirectory;
                        string selfDir = Path.GetDirectoryName(self.Location);
                        if (!string.IsNullOrEmpty(baseDir) && !string.IsNullOrEmpty(selfDir) && !baseDir.TrimEnd('\\','/').Equals(selfDir.TrimEnd('\\','/'), StringComparison.OrdinalIgnoreCase))
                            return true;
                    } catch { }
                }
                return false;
            } catch { return false; }
        }

        public static string GetHWID()
        {
            // Matches EllenAuth.cs / KeyAuth.cs: WindowsIdentity SID S-1-5-21-... works in DLL injected process, EXE, Web (if Windows), else fallback
            try
            {
                var sid = WindowsIdentity.GetCurrent()?.User?.Value;
                if (!string.IsNullOrEmpty(sid))
                    return sid;
            }
            catch { }
            // Fallback for Web/APK/non-Windows: hash of machine identifiers
            string raw = Environment.MachineName + Environment.ProcessorCount + Environment.UserName + Environment.GetEnvironmentVariable("APPDATA");
            // Add platform for APK/Web stability
            try { raw += System.Net.Dns.GetHostName(); } catch { }
            using (var sha = SHA256.Create())
            {
                var hash = sha.ComputeHash(Encoding.UTF8.GetBytes(raw));
                return BitConverter.ToString(hash).Replace("-", "").Substring(0, 32).ToLower();
            }
        }

        // Optional: checksum of host file for integrity (KeyAuth does checksum(Process.MainModule.FileName) MD5)
        // DLL-safe: uses Process.MainModule.FileName (host EXE hash, not Assembly.Location which would point to DLL)
        // For APK/Web, returns empty — server ignores missing hash
        public static string checksum(string filename)
        {
            try
            {
                if (string.IsNullOrEmpty(filename) || !File.Exists(filename)) return "";
                using (var md = MD5.Create())
                using (var fs = File.OpenRead(filename))
                {
                    var hash = md.ComputeHash(fs);
                    return BitConverter.ToString(hash).Replace("-", "").ToLowerInvariant();
                }
            }
            catch { return ""; }
        }
        public static string checksumHost() { try { return checksum(Process.GetCurrentProcess().MainModule.FileName); } catch { return ""; } }

        private static void error(string message)
        {
            // DLL-safe error: don't kill host process when IsLibraryMode, just throw; EXE may optionally exit
            if (IsLibraryMode && !KillHostOnError)
                throw new EllenAuthException(message);

            // EXE mode: log + show + exit like KeyAuth (but without killing DLL host)
            try
            {
                string folder = @"Logs", file = Path.Combine(folder, "ErrorLogs.txt");
                if (!Directory.Exists(folder)) Directory.CreateDirectory(folder);
                if (!File.Exists(file)) File.WriteAllText(file, DateTime.Now + " > start of error logs" + Environment.NewLine);
                File.AppendAllText(file, DateTime.Now + $" > {message}" + Environment.NewLine);
            } catch { }
            throw new EllenAuthException(message);
        }

        // ---------- init / CheckInit ----------
        public async Task<bool> InitAsync()
        {
            var url = $"{apiUrl}/api/v1/{name}/init";
            var payload = new Dictionary<string, object>
            {
                ["version"] = version,
                ["secret"] = secret,
                ["ownerid"] = ownerid,
                // Optional KeyAuth compat fields — server will ignore if not needed, but keeps parity
                ["hash"] = checksumHost(),
                ["enckey"] = enckey?.Substring(0, Math.Min(16, enckey.Length)),
            };
            var bodyJson = json.Serialize(payload);
            HttpResponseMessage res = null;
            string body = "";
            try
            {
                res = await http.PostAsync(url, new StringContent(bodyJson, Encoding.UTF8, "application/json"));
                body = await res.Content.ReadAsStringAsync();
            }
            catch (TaskCanceledException) {
                throw new EllenAuthException($"Init timeout (15s) — server slow or offline. API: {apiUrl}. If you just registered, try Login — account may have been created.");
            }
            catch (Exception ex) {
                if (ex.Message.Contains("A task was canceled") || ex.Message.Contains("canceled"))
                    throw new EllenAuthException($"Init timeout (15s) — server slow or offline. API: {apiUrl}. If you just registered, try Login.");
                throw new EllenAuthException($"Init network error: {ex.Message}. API: {apiUrl}");
            }

            Dictionary<string, object> dict = null;
            try { dict = json.Deserialize<Dictionary<string, object>>(body); } catch { }

            if (res.IsSuccessStatusCode)
            {
                bool success = ExtractBool(dict, body, "success");
                if (success)
                {
                    Initialized = true;
                    // capture sessionid/sessionToken if server sent it (KeyAuth regex: "sessionid")
                    try
                    {
                        object tok = null;
                        if (dict != null)
                        {
                            if (dict.TryGetValue("sessionid", out tok) && tok != null) initSessionId = tok.ToString();
                            else if (dict.TryGetValue("sessionToken", out tok) && tok != null) initSessionId = tok.ToString();
                            else if (dict.TryGetValue("session_token", out tok) && tok != null) initSessionId = tok.ToString();
                            else if (dict.TryGetValue("data", out var d) && d is Dictionary<string, object> dd && dd.TryGetValue("init_token", out var it)) initSessionId = it?.ToString();
                        }
                    } catch { }
                    return true;
                }
            }
            // Surface paused / version mismatch with downloadLink if present (live API 2026)
            string msg = ExtractString(dict, "message") ?? ExtractString(dict, "detail") ?? body;
            if (dict != null)
            {
                if (dict.TryGetValue("paused", out var pausedObj) && pausedObj is bool pb && pb)
                    msg += " (Application is paused)";
                if (dict.TryGetValue("data", out var dataObj) && dataObj is Dictionary<string, object> dataDict)
                {
                    if (dataDict.TryGetValue("downloadLink", out var dl) && dl != null && !string.IsNullOrWhiteSpace(dl.ToString()))
                        msg += $" | Download: {dl}";
                    if (dataDict.TryGetValue("server_version", out var sv) && sv != null)
                        msg += $" (server version {sv})";
                }
            }
            throw new EllenAuthException($"Init failed: {msg}");
        }

        // Sync wrapper like KeyAuth api.init() — blocks, sets response
        public void init()
        {
            try { InitAsync().GetAwaiter().GetResult(); response.success = true; response.message = "Initialized"; }
            catch (EllenAuthException ex) { response.success = false; response.message = ex.Message; throw; }
            catch (Exception ex) { response.success = false; response.message = ex.Message; throw new EllenAuthException(ex.Message); }
        }

        public void CheckInit()
        {
            if (!Initialized) throw new EllenAuthException("Call init() / InitAsync() first — KeyAuth.API.CheckInit alias: CheckInit()");
        }
        private void EnsureInit() { CheckInit(); }

        // ---------- License ----------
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
                        if (DateTime.TryParse(exp.ToString(), out var dt)) { Expiry = dt; user_data.subscriptions = new List<Data> { new Data { subscription = d.TryGetValue("subscription", out var s) ? s?.ToString() : "default", expiry = ((DateTimeOffset)dt).ToUnixTimeSeconds().ToString() } }; }
                    }
                } catch { }
                response.success = true; response.message = ExtractString(dict, "message") ?? "License validated";
                return dict;
            }

            string detail = ExtractString(dict, "detail") ?? ExtractString(dict, "message") ?? body;
            response.success = false; response.message = detail;
            throw new EllenAuthException($"License failed: {detail}");
        }

        // KeyAuth alias: void license(string key) — sync
        public void license(string key) { string hwid = GetHWID(); LicenseAsync(key, hwid).GetAwaiter().GetResult(); }

        public DateTime? Expiry { get; private set; }
        public app_data_class app_data = new app_data_class();
        public user_data_class user_data = new user_data_class();
        public class app_data_class { public string numUsers { get; set; } public string numOnlineUsers { get; set; } public string numKeys { get; set; } public string version { get; set; } public string customerPanelLink { get; set; } public string downloadLink { get; set; } }
        public class user_data_class { public string username { get; set; } public string hwid { get; set; } public string ip { get; set; } public string createdate { get; set; } public string lastlogin { get; set; } public List<Data> subscriptions { get; set; } = new List<Data>(); }
        public class Data { public string subscription { get; set; } public string expiry { get; set; } public string timeleft { get; set; } }
        public class msg { public string message { get; set; } public string author { get; set; } public string timestamp { get; set; } }
        public class users { public string credential { get; set; } public string hwid { get; set; } public string ip { get; set; } }

        // ---------- expirydaysleft ----------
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

        // ---------- setvar / getvar ----------
        public async Task<bool> setvar(string var, string data)
        {
            EnsureInit();
            if (string.IsNullOrEmpty(SessionToken)) throw new EllenAuthException("Not logged in — no session_token");
            var url = $"{apiUrl}/api/v1/{name}/setvar";
            var payload = new Dictionary<string, object> { ["var"] = var, ["data"] = data, ["session_token"] = SessionToken, ["ownerid"] = ownerid };
            var bodyJson = json.Serialize(payload);
            var res = await http.PostAsync(url, new StringContent(bodyJson, Encoding.UTF8, "application/json"));
            var body = await res.Content.ReadAsStringAsync();
            var dict = json.Deserialize<Dictionary<string, object>>(body);
            if (res.IsSuccessStatusCode && ExtractBool(dict, body, "success")) { response.success = true; response.message = "Var set"; return true; }
            response.success = false; response.message = ExtractString(dict, "message") ?? body;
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
                if (dict.TryGetValue("response", out resp) && resp != null) { response.success = true; return resp.ToString(); }
                if (dict.TryGetValue("message", out resp) && resp != null) { response.success = true; return resp.ToString(); }
            }
            response.success = false;
            throw new EllenAuthException($"getvar failed: {ExtractString(dict, "message") ?? body}");
        }

        // KeyAuth alias: string var(string varid) — global var (no session required, unless authed)
        public async Task<string> varAsync(string varid)
        {
            EnsureInit();
            var url = $"{apiUrl}/api/v1/{name}/var";
            var payload = new Dictionary<string, object> { ["var_id"] = varid, ["session_token"] = SessionToken ?? initSessionId, ["ownerid"] = ownerid };
            var bodyJson = json.Serialize(payload);
            var res = await http.PostAsync(url, new StringContent(bodyJson, Encoding.UTF8, "application/json"));
            var body = await res.Content.ReadAsStringAsync();
            var dict = json.Deserialize<Dictionary<string, object>>(body);
            if (res.IsSuccessStatusCode && ExtractBool(dict, body, "success"))
            {
                if (dict.TryGetValue("data", out var d) && d is Dictionary<string, object> dd && dd.TryGetValue("value", out var v)) return v?.ToString();
            }
            throw new EllenAuthException($"var failed: {ExtractString(dict, "message") ?? body}");
        }
        public string var(string varid) => varAsync(varid).GetAwaiter().GetResult();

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
                    if (d.TryGetValue("customerPanelLink", out v)) app_data.customerPanelLink = v?.ToString();
                    if (d.TryGetValue("downloadLink", out v)) app_data.downloadLink = v?.ToString();
                }
                response.success = true; response.message = "Stats fetched";
                return;
            }
            response.success = false;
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
                bool ok = res.IsSuccessStatusCode && ExtractBool(dict, body, "success");
                response.success = ok; response.message = ExtractString(dict, "message") ?? body;
                return ok;
            }
            catch { return false; }
        }
        // KeyAuth alias: check() — no HttpListener, stateless
        public void check() { bool ok = ValidateAsync().GetAwaiter().GetResult(); if (!ok) throw new EllenAuthException(response.message ?? "Session invalid"); }
        public bool checkblack()
        {
            EnsureInit();
            string hwid = GetHWID();
            var url = $"{apiUrl}/api/v1/{name}/check-blacklist";
            var payload = new Dictionary<string, object> { ["hwid"] = hwid, ["ownerid"] = ownerid };
            var bodyJson = json.Serialize(payload);
            var res = http.PostAsync(url, new StringContent(bodyJson, Encoding.UTF8, "application/json")).GetAwaiter().GetResult();
            var body = res.Content.ReadAsStringAsync().GetAwaiter().GetResult();
            var dict = json.Deserialize<Dictionary<string, object>>(body);
            // success indicates not blacklisted? In our backend success=false means blacklisted
            // compat: return true if blacklisted
            if (dict != null && dict.TryGetValue("data", out var d) && d is Dictionary<string, object> dd && dd.TryGetValue("blacklisted", out var bl))
            {
                if (bl is bool b) return b;
                if (bool.TryParse(bl?.ToString(), out var pb)) return pb;
            }
            bool notBl = ExtractBool(dict, body, "success");
            return !notBl;
        }

        // ---------- Register / Login (KeyAuth 3-field pattern: username + pass + key) ----------
        // Live API 2026-09: register requires expires_at (null/"0" = lifetime, or ISO-8601). Default null keeps lifetime.
        public async Task<Dictionary<string, object>> RegisterAsync(string username, string password, string key, string hwid = null, string subscription = null, string email = "", string expiresAt = null)
        {
            if (string.IsNullOrWhiteSpace(hwid)) hwid = GetHWID();
            var url = $"{apiUrl}/api/v1/{name}/register";
            var payload = new Dictionary<string, object>
            {
                ["username"] = username,
                ["pass"] = password,
                ["key"] = key,
                ["hwid"] = hwid,
                ["ownerid"] = ownerid,
                ["expires_at"] = expiresAt  // null = lifetime, server expects key to exist (422 if missing)
            };
            if (!string.IsNullOrWhiteSpace(subscription)) payload["subscription"] = subscription;
            if (!string.IsNullOrWhiteSpace(email)) payload["email"] = email;
            var bodyJson = json.Serialize(payload);
            HttpResponseMessage res;
            string body;
            try
            {
                res = await http.PostAsync(url, new StringContent(bodyJson, Encoding.UTF8, "application/json"));
                body = await res.Content.ReadAsStringAsync();
            }
            catch (TaskCanceledException) { response.success = false; response.message = "Register timeout (15s) — server slow. If user was created, try Login tab."; throw new EllenAuthException($"Register timeout (15s) — server slow. If user was created, try Login. API: {apiUrl}"); }
            catch (Exception ex) {
                if (ex.Message.Contains("A task was canceled") || ex.Message.Contains("canceled")) { response.success = false; response.message = "Register timeout — try Login, account may already exist."; throw new EllenAuthException("Register timeout — server slow. Please try Login with same credentials."); }
                throw new EllenAuthException($"Register network error: {ex.Message}");
            }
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
                try
                {
                    if (dict != null && dict.TryGetValue("info", out var inf) && inf is Dictionary<string, object> d && d.TryGetValue("expires_at", out var exp) && exp != null)
                    { if (DateTime.TryParse(exp.ToString(), out var dt)) Expiry = dt; if (d.TryGetValue("subscription", out var s)) user_data.subscriptions = new List<Data>{ new Data{ subscription=s?.ToString(), expiry = ((DateTimeOffset)(Expiry ?? DateTime.UtcNow)).ToUnixTimeSeconds().ToString()}}; user_data.username = username; user_data.hwid = hwid; }
                    else if (dict != null && dict.TryGetValue("expires_at", out var exp2) && exp2 != null)
                    { if (DateTime.TryParse(exp2.ToString(), out var dt2)) Expiry = dt2; }
                } catch { }
                response.success = true; response.message = ExtractString(dict, "message") ?? "Registered";
                return dict;
            }
            string detail = ExtractString(dict, "detail") ?? ExtractString(dict, "message") ?? body;
            response.success = false; response.message = detail;
            throw new EllenAuthException($"Register failed: {detail}");
        }
        // Sync alias like KeyAuth: void register(string username, string pass, string key, string email="")
        public void register(string username, string pass, string key, string email = "", string expiresAt = null)
        {
            CheckInit();
            try { RegisterAsync(username, pass, key, null, null, email, expiresAt).GetAwaiter().GetResult(); response.success = true; }
            catch (EllenAuthException) { throw; }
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
            HttpResponseMessage res;
            string body;
            try
            {
                res = await http.PostAsync(url, new StringContent(bodyJson, Encoding.UTF8, "application/json"));
                body = await res.Content.ReadAsStringAsync();
            }
            catch (TaskCanceledException) { response.success = false; response.message = "Login timeout (15s) — server slow."; throw new EllenAuthException("Login timeout (15s) — server slow. Please retry."); }
            catch (Exception ex)
            {
                if (ex.Message.Contains("A task was canceled") || ex.Message.Contains("canceled")) { response.success = false; response.message = "Login timeout — server slow."; throw new EllenAuthException("Login timeout — server slow. Please retry."); }
                throw new EllenAuthException($"Login network error: {ex.Message}");
            }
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
                try
                {
                    if (dict != null && dict.TryGetValue("info", out var inf) && inf is Dictionary<string, object> d && d.TryGetValue("expires_at", out var exp) && exp != null)
                    { if (DateTime.TryParse(exp.ToString(), out var dt)) Expiry = dt; if (d.TryGetValue("subscription", out var s)) user_data.subscriptions = new List<Data>{ new Data{ subscription=s?.ToString(), expiry=((DateTimeOffset)(Expiry ?? DateTime.UtcNow)).ToUnixTimeSeconds().ToString()}}; user_data.username = username; user_data.hwid = hwid; }
                } catch { }
                response.success = true; response.message = ExtractString(dict, "message") ?? "Login successful";
                return dict;
            }
            string detail = ExtractString(dict, "detail") ?? ExtractString(dict, "message") ?? body;
            response.success = false; response.message = detail;
            throw new EllenAuthException($"Login failed: {detail}");
        }
        public void login(string username, string pass) { CheckInit(); try { LoginAsync(username, pass).GetAwaiter().GetResult(); response.success = true; } catch (EllenAuthException) { throw; } }

        // ---------- Additional KeyAuth parity methods ----------
        public async Task logoutAsync()
        {
            CheckInit();
            if (string.IsNullOrEmpty(SessionToken)) throw new EllenAuthException("No session to logout");
            var url = $"{apiUrl}/api/v1/{name}/logout";
            var payload = new Dictionary<string, object> { ["session_token"] = SessionToken, ["ownerid"] = ownerid };
            var bodyJson = json.Serialize(payload);
            var res = await http.PostAsync(url, new StringContent(bodyJson, Encoding.UTF8, "application/json"));
            var body = await res.Content.ReadAsStringAsync();
            var dict = json.Deserialize<Dictionary<string, object>>(body);
            if (res.IsSuccessStatusCode && ExtractBool(dict, body, "success")) { SessionToken = null; response.success = true; return; }
            throw new EllenAuthException($"logout failed: {ExtractString(dict, "message") ?? body}");
        }
        public void logout() => logoutAsync().GetAwaiter().GetResult();

        public async Task banAsync(string reason = null)
        {
            CheckInit();
            if (string.IsNullOrEmpty(SessionToken)) throw new EllenAuthException("No session for ban");
            var url = $"{apiUrl}/api/v1/{name}/ban";
            var payload = new Dictionary<string, object> { ["session_token"] = SessionToken, ["reason"] = reason, ["ownerid"] = ownerid };
            var bodyJson = json.Serialize(payload);
            var res = await http.PostAsync(url, new StringContent(bodyJson, Encoding.UTF8, "application/json"));
            var body = await res.Content.ReadAsStringAsync();
            var dict = json.Deserialize<Dictionary<string, object>>(body);
            if (res.IsSuccessStatusCode && ExtractBool(dict, body, "success")) { response.success = true; return; }
            throw new EllenAuthException($"ban failed: {ExtractString(dict, "message") ?? body}");
        }
        public void ban(string reason = null) => banAsync(reason).GetAwaiter().GetResult();

        public async Task upgradeAsync(string username, string key)
        {
            CheckInit();
            var url = $"{apiUrl}/api/v1/{name}/upgrade";
            var payload = new Dictionary<string, object> { ["username"] = username, ["key"] = key, ["ownerid"] = ownerid };
            var bodyJson = json.Serialize(payload);
            var res = await http.PostAsync(url, new StringContent(bodyJson, Encoding.UTF8, "application/json"));
            var body = await res.Content.ReadAsStringAsync();
            var dict = json.Deserialize<Dictionary<string, object>>(body);
            if (res.IsSuccessStatusCode && ExtractBool(dict, body, "success")) { response.success = true; return; }
            throw new EllenAuthException($"upgrade failed: {ExtractString(dict, "message") ?? body}");
        }
        public void upgrade(string username, string key) => upgradeAsync(username, key).GetAwaiter().GetResult();

        public async Task changeUsernameAsync(string newUsername)
        {
            CheckInit();
            if (string.IsNullOrEmpty(SessionToken)) throw new EllenAuthException("Not logged in");
            var url = $"{apiUrl}/api/v1/{name}/changeUsername";
            var payload = new Dictionary<string, object> { ["session_token"] = SessionToken, ["newUsername"] = newUsername, ["ownerid"] = ownerid };
            var bodyJson = json.Serialize(payload);
            var res = await http.PostAsync(url, new StringContent(bodyJson, Encoding.UTF8, "application/json"));
            var body = await res.Content.ReadAsStringAsync();
            var dict = json.Deserialize<Dictionary<string, object>>(body);
            if (res.IsSuccessStatusCode && ExtractBool(dict, body, "success")) { user_data.username = newUsername; response.success = true; return; }
            throw new EllenAuthException($"changeUsername failed: {ExtractString(dict, "message") ?? body}");
        }
        public void changeUsername(string newUsername) => changeUsernameAsync(newUsername).GetAwaiter().GetResult();

        public async Task<List<users>> fetchOnlineAsync()
        {
            CheckInit();
            var url = $"{apiUrl}/api/v1/{name}/fetchOnline";
            var payload = new Dictionary<string, object> { ["session_token"] = SessionToken, ["ownerid"] = ownerid };
            var bodyJson = json.Serialize(payload);
            var res = await http.PostAsync(url, new StringContent(bodyJson, Encoding.UTF8, "application/json"));
            var body = await res.Content.ReadAsStringAsync();
            var dict = json.Deserialize<Dictionary<string, object>>(body);
            if (res.IsSuccessStatusCode && ExtractBool(dict, body, "success"))
            {
                // server returns {"users": [{credential,hwid,ip}]}
                if (dict.TryGetValue("users", out var u) && u is System.Collections.ArrayList al)
                {
                    var list = new List<users>();
                    foreach (var item in al)
                        if (item is Dictionary<string, object> d)
                            list.Add(new users { credential = d.TryGetValue("credential", out var c) ? c?.ToString() : "", hwid = d.TryGetValue("hwid", out var h) ? h?.ToString() : "", ip = d.TryGetValue("ip", out var ip) ? ip?.ToString() : "" });
                    return list;
                }
                if (dict.TryGetValue("users", out var arr) && arr is object[] oa)
                {
                    var list = new List<users>();
                    foreach (var item in oa)
                        if (item is Dictionary<string, object> d)
                            list.Add(new users { credential = d.TryGetValue("credential", out var c) ? c?.ToString() : "" });
                    return list;
                }
                return new List<users>();
            }
            throw new EllenAuthException($"fetchOnline failed: {ExtractString(dict, "message") ?? body}");
        }
        public List<users> fetchOnline() => fetchOnlineAsync().GetAwaiter().GetResult();

        public async Task<string> webhookAsync(string webid, string param = "", string bodyParam = "", string conttype = "")
        {
            CheckInit();
            if (string.IsNullOrEmpty(SessionToken)) throw new EllenAuthException("Not logged in for webhook");
            var url = $"{apiUrl}/api/v1/{name}/webhook";
            var payload = new Dictionary<string, object> { ["webid"] = webid, ["param"] = param, ["body"] = bodyParam, ["conttype"] = conttype, ["session_token"] = SessionToken, ["ownerid"] = ownerid };
            var bodyJson = json.Serialize(payload);
            var res = await http.PostAsync(url, new StringContent(bodyJson, Encoding.UTF8, "application/json"));
            var body = await res.Content.ReadAsStringAsync();
            var dict = json.Deserialize<Dictionary<string, object>>(body);
            if (res.IsSuccessStatusCode && ExtractBool(dict, body, "success"))
            {
                if (dict.TryGetValue("response", out var r)) return r?.ToString();
            }
            throw new EllenAuthException($"webhook failed: {ExtractString(dict, "message") ?? body}");
        }
        public string webhook(string webid, string param = "", string bodyParam = "", string conttype = "") => webhookAsync(webid, param, bodyParam, conttype).GetAwaiter().GetResult();

        public async Task<byte[]> downloadAsync(string fileid)
        {
            CheckInit();
            if (string.IsNullOrEmpty(SessionToken)) throw new EllenAuthException("Not logged in for download");
            var url = $"{apiUrl}/api/v1/{name}/file";
            var payload = new Dictionary<string, object> { ["fileid"] = fileid, ["session_token"] = SessionToken, ["ownerid"] = ownerid };
            var bodyJson = json.Serialize(payload);
            var res = await http.PostAsync(url, new StringContent(bodyJson, Encoding.UTF8, "application/json"));
            var body = await res.Content.ReadAsStringAsync();
            var dict = json.Deserialize<Dictionary<string, object>>(body);
            if (res.IsSuccessStatusCode && ExtractBool(dict, body, "success"))
            {
                if (dict.TryGetValue("contents", out var c) && c != null)
                {
                    try { return Convert.FromBase64String(c.ToString()); } catch { return Encoding.UTF8.GetBytes(c.ToString()); }
                }
            }
            throw new EllenAuthException($"download failed: {ExtractString(dict, "message") ?? body}");
        }
        public byte[] download(string fileid) => downloadAsync(fileid).GetAwaiter().GetResult();

        public async Task logAsync(string message)
        {
            CheckInit();
            var url = $"{apiUrl}/api/v1/{name}/log";
            var payload = new Dictionary<string, object> { ["message"] = message, ["pcuser"] = Environment.UserName, ["session_token"] = SessionToken, ["ownerid"] = ownerid };
            var bodyJson = json.Serialize(payload);
            await http.PostAsync(url, new StringContent(bodyJson, Encoding.UTF8, "application/json"));
            // no throw — logging is fire-and-forget DLL-safe
        }
        public void log(string message) => logAsync(message).GetAwaiter().GetResult();

        public async Task forgotAsync(string username, string email)
        {
            CheckInit();
            var url = $"{apiUrl}/api/v1/{name}/forgot";
            var payload = new Dictionary<string, object> { ["username"] = username, ["email"] = email, ["ownerid"] = ownerid };
            var bodyJson = json.Serialize(payload);
            var res = await http.PostAsync(url, new StringContent(bodyJson, Encoding.UTF8, "application/json"));
            var body = await res.Content.ReadAsStringAsync();
            var dict = json.Deserialize<Dictionary<string, object>>(body);
            if (res.IsSuccessStatusCode && ExtractBool(dict, body, "success")) { response.success = true; return; }
            throw new EllenAuthException($"forgot failed: {ExtractString(dict, "message") ?? body}");
        }
        public void forgot(string username, string email) => forgotAsync(username, email).GetAwaiter().GetResult();

        // Web login via HttpListener is intentionally NOT implemented — HttpListener requires URLACL and kills DLL portability.
        // For website usage (localhost/website), use normal login() via fetch/HttpClient instead (same stateless HTTP, works anywhere).
        // If you MUST mimic KeyAuth web_login(), call login() with token param via custom endpoint — not needed for DLL.

        // helpers: tolerant extractors for Dictionary<string,object> + fallback raw body scan
        private static bool ExtractBool(Dictionary<string, object> dict, string raw, string key)
        {
            if (dict != null && dict.TryGetValue(key, out var v) && v != null)
            {
                if (v is bool b) return b;
                if (bool.TryParse(v.ToString(), out var pb)) return pb;
                if (v.ToString() == "1") return true;
                if (v.ToString() == "0") return false;
            }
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

        // ---------- response_struct parity with KeyAuth ----------
        public response_class response = new response_class();
        public class response_class { public bool success { get; set; } public string message { get; set; } public string sessionid { get; set; } }

        // ---------- In-App Chat (Phase 1) — real implementation ----------
        public class ChatMsg { public string sender { get; set; } public string message { get; set; } public string timestamp { get; set; } }
        public async Task<bool> chatsendAsync(string message, string channel)
        {
            CheckInit(); if (string.IsNullOrEmpty(SessionToken)) throw new EllenAuthException("Not logged in for chatsend");
            if (string.IsNullOrWhiteSpace(channel)) channel = "general";
            var url = $"{apiUrl}/api/v1/{name}/chatsend";
            var payload = new Dictionary<string, object> { ["session_token"] = SessionToken, ["channel"] = channel, ["message"] = message, ["ownerid"] = ownerid };
            var bodyJson = json.Serialize(payload);
            var res = await http.PostAsync(url, new StringContent(bodyJson, Encoding.UTF8, "application/json"));
            var body = await res.Content.ReadAsStringAsync();
            var dict = json.Deserialize<Dictionary<string, object>>(body);
            if (res.IsSuccessStatusCode && ExtractBool(dict, body, "success")) { response.success = true; response.message = "Message sent"; return true; }
            throw new EllenAuthException($"chatsend failed: {ExtractString(dict, "message") ?? body}");
        }
        public bool chatsend(string message, string channel) => chatsendAsync(message, channel).GetAwaiter().GetResult();
        public async Task<List<ChatMsg>> chatgetAsync(string channel)
        {
            CheckInit(); if (string.IsNullOrEmpty(SessionToken)) throw new EllenAuthException("Not logged in for chatget");
            if (string.IsNullOrWhiteSpace(channel)) channel = "general";
            var url = $"{apiUrl}/api/v1/{name}/chatget";
            var payload = new Dictionary<string, object> { ["session_token"] = SessionToken, ["channel"] = channel, ["ownerid"] = ownerid };
            var bodyJson = json.Serialize(payload);
            var res = await http.PostAsync(url, new StringContent(bodyJson, Encoding.UTF8, "application/json"));
            var body = await res.Content.ReadAsStringAsync();
            var dict = json.Deserialize<Dictionary<string, object>>(body);
            if (res.IsSuccessStatusCode && ExtractBool(dict, body, "success"))
            {
                var list = new List<ChatMsg>();
                if (dict != null && dict.TryGetValue("messages", out var m) && m is System.Collections.ArrayList al)
                {
                    foreach (var item in al) if (item is Dictionary<string, object> d) list.Add(new ChatMsg { sender = d.TryGetValue("sender", out var s) ? s?.ToString() : "", message = d.TryGetValue("message", out var mm) ? mm?.ToString() : "", timestamp = d.TryGetValue("timestamp", out var t) ? t?.ToString() : "" });
                }
                else if (dict != null && dict.TryGetValue("messages", out var m2) && m2 is object[] oa)
                {
                    foreach (var item in oa) if (item is Dictionary<string, object> d) list.Add(new ChatMsg { sender = d.TryGetValue("sender", out var s) ? s?.ToString() : "", message = d.TryGetValue("message", out var mm) ? mm?.ToString() : "" });
                }
                response.success = true; return list;
            }
            throw new EllenAuthException($"chatget failed: {ExtractString(dict, "message") ?? body}");
        }
        public List<ChatMsg> chatget(string channel) => chatgetAsync(channel).GetAwaiter().GetResult();
        // Legacy aliases for KeyAuth parity (different signatures)
        public List<msg> chatget_old_alias(string channel) => new List<msg>();
        // Button parity: old KeyAuth button(string) used HttpListener to wait for website click — not DLL-safe, use webhook instead
        public void button(string name) { throw new NotImplementedException("button() uses HttpListener (not DLL-safe). Use webhook()/log() instead for DLL."); }
    }

    // KeyAuth compat alias: api Auth = new api(name, ownerid, secret, version, apiUrl)
    public class api : EllenAuth
    {
        public api(string name, string ownerid, string secret, string version, string apiUrl = "http://fi16.bot-hosting.cloud:26139") : base(name, ownerid, secret, version, apiUrl) { }
        // keep KeyAuth lowercase method names as aliases (register/login already lowercase)
    }

    // BootstrapRuntime helper for DLL injection / EXE dual entry — mirrors AotForms/BootstrapRuntime.cs
    // EXE: Main() will handle init via Form1_Load async (so UI shows immediately).
    // DLL: injected process has no Main(), so static ctor auto-inits on first access via DllMain Load().
    // We do NON-BLOCKING init here (fire-and-forget Task) so EXE UI doesn't freeze 8s if API offline.
    public static class BootstrapRuntime
    {
        // Live hosted API — fi16.bot-hosting.cloud:26139 (http, not https, port 26139)
        public static readonly api Auth = new api(
            "raff2",
            "TOUPPMTMC6",
            "501b3d87e2b03a5be7d44d80b6e5fdb46f4bd07f4bc3f1dbc35854019121757d",
            "2.5",
            "http://fi16.bot-hosting.cloud:26139"
        );
        static BootstrapRuntime()
        {
            // Fire-and-forget async init — never block UI thread or DLL injection thread for long
            try
            {
                System.Threading.Tasks.Task.Run(async () =>
                {
                    try { await Auth.InitAsync(); if (Auth.Initialized) await Auth.ValidateAsync(); } catch { }
                });
            }
            catch { }
        }
        public static bool IsInitialized => Auth.Initialized;
        // Explicit async helper for DLLs that want to await: await BootstrapRuntime.EnsureInitializedAsync()
        public static async System.Threading.Tasks.Task<bool> EnsureInitializedAsync()
        {
            if (Auth.Initialized) return true;
            try { await Auth.InitAsync(); return Auth.Initialized; } catch { return false; }
        }
    }
}
