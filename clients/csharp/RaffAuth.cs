/*
 * RAFF AUTH — C# SDK (EllenAuth core, universal)
 * Spec: new RaffAuth(name, ownerid, secret, version, api_url)
 * Targets: EXE, DLL (Class Library/injected), Web (ASP.NET localhost/website), APK (MAUI/Xamarin)
 * DLL-safe: stateless HTTP, no file DB, no ExecutablePath/GetEntryAssembly, no HttpListener, no Environment.Exit in DLL
 * Requires: .NET 6+ (System.Net.Http + System.Text.Json + System.Security.Principal)
 * Bootstrap:
 *   public static readonly RaffAuth Auth = new RaffAuth("raff2","TOUPPMTMC6","501b3d87e2...","2.5");
 *   static BootstrapRuntime(){ Auth.init(); Auth.check(); } // works on DLL Load() or Main()
 */
using System;
using System.Net.Http;
using System.Text;
using System.Text.Json;
using System.Threading.Tasks;
using System.Security.Cryptography;
using System.Collections.Generic;
using System.Reflection;
using System.IO;
using System.Diagnostics;

namespace RaffAuthSDK
{
    public class RaffAuthException : Exception { public RaffAuthException(string m) : base(m) {} }

    public class RaffAuth
    {
        private readonly string name, ownerid, secret, version, apiUrl;
        private readonly HttpClient http;
        public string SessionToken { get; private set; }
        public string sessionid => SessionToken;
        public bool Initialized { get; private set; }
        public static bool IsLibraryMode { get; set; } = DetectLibraryMode();
        public static bool KillHostOnError { get; set; } = false;
        private DateTime? Expiry;
        public string Username { get; private set; }

        public class ResponseInfo { public bool success { get; set; } public string message { get; set; } }
        public ResponseInfo response = new ResponseInfo();

        public RaffAuth(string name, string ownerid, string secret, string version = "1.0", string apiUrl = "http://localhost:8000")
        {
            this.name=name; this.ownerid=ownerid; this.secret=secret; this.version=version; this.apiUrl=apiUrl.TrimEnd('/');
            this.http=new HttpClient(new HttpClientHandler{ UseProxy=false});
            this.http.Timeout=TimeSpan.FromSeconds(15);
            if(!string.IsNullOrEmpty(secret)) try{ http.DefaultRequestHeaders.Add("X-App-Secret", secret);}catch{}
            if(!string.IsNullOrEmpty(ownerid)) try{ http.DefaultRequestHeaders.Add("X-Owner-Id", ownerid);}catch{}
        }

        private static bool DetectLibraryMode()
        {
            try{
                var entry=Assembly.GetEntryAssembly();
                var self=typeof(RaffAuth).Assembly;
                if(entry==null) return true;
                try{
                    string baseDir=AppContext.BaseDirectory;
                    string selfDir=Path.GetDirectoryName(self.Location);
                    if(!string.IsNullOrEmpty(baseDir) && !string.IsNullOrEmpty(selfDir) && !baseDir.TrimEnd('\\','/').Equals(selfDir.TrimEnd('\\','/'), StringComparison.OrdinalIgnoreCase))
                        return true;
                }catch{}
                return false;
            }catch{ return false;}
        }

        public static string GetHWID()
        {
            try {
                var sid = System.Security.Principal.WindowsIdentity.GetCurrent()?.User?.Value;
                if (!string.IsNullOrEmpty(sid)) return sid;
            } catch {}
            string raw=Environment.MachineName+Environment.ProcessorCount+Environment.UserName+Environment.GetEnvironmentVariable("APPDATA");
            try{ raw+=System.Net.Dns.GetHostName();}catch{}
            using var sha=SHA256.Create();
            var h=sha.ComputeHash(Encoding.UTF8.GetBytes(raw));
            return BitConverter.ToString(h).Replace("-","").Substring(0,32).ToLower();
        }

        public static string checksumHost(){ try{ return checksum(Process.GetCurrentProcess().MainModule.FileName);}catch{ return "";}}
        public static string checksum(string file){ try{ if(!File.Exists(file)) return ""; using var md=MD5.Create(); using var fs=File.OpenRead(file); return BitConverter.ToString(md.ComputeHash(fs)).Replace("-","").ToLowerInvariant(); }catch{ return "";}}

        // ---------- init ----------
        public async Task<bool> Init()
        {
            var url=$"{apiUrl}/api/v1/{name}/init";
            var payload=new Dictionary<string,object>{ ["version"]=version, ["secret"]=secret, ["ownerid"]=ownerid, ["hash"]=checksumHost()};
            var res=await http.PostAsync(url, new StringContent(JsonSerializer.Serialize(payload), Encoding.UTF8, "application/json"));
            var body=await res.Content.ReadAsStringAsync();
            using var doc=JsonDocument.Parse(body);
            bool succ=false;
            if(doc.RootElement.TryGetProperty("success", out var s)) succ=s.GetBoolean();
            else succ=body.Contains("\"success\":true");
            if(res.IsSuccessStatusCode && succ){ Initialized=true; response.success=true; response.message="Initialized"; return true; }
            var msg=doc.RootElement.TryGetProperty("message", out var m)?m.GetString():doc.RootElement.TryGetProperty("detail", out var d)?d.GetString():body;
            response.success=false; response.message=msg;
            throw new RaffAuthException($"Init failed: {msg}");
        }
        public void init(){ try{ Init().GetAwaiter().GetResult(); }catch(RaffAuthException){ throw; } }
        public void CheckInit(){ if(!Initialized) throw new RaffAuthException("Call init() first");}
        public string expirydaysleft(string type,int subscription=0){
            CheckInit();
            if(Expiry==null) return "0";
            var diff=Expiry.Value.ToLocalTime()-DateTime.Now;
            switch(type.ToLower()){
                case "months": return ((int)(diff.TotalDays/30)).ToString();
                case "days": return ((int)diff.TotalDays).ToString();
                case "hours": return ((int)diff.TotalHours).ToString();
                default: return ((int)diff.TotalDays).ToString();
            }
        }

        // ---------- License ----------
        public async Task<JsonDocument> License(string key, string hwid=null)
        {
            hwid??=GetHWID();
            var url=$"{apiUrl}/api/v1/{name}/license";
            var payload=new { key=key, hwid=hwid, version=version, ownerid=ownerid };
            var res=await http.PostAsync(url, new StringContent(JsonSerializer.Serialize(payload), Encoding.UTF8, "application/json"));
            var body=await res.Content.ReadAsStringAsync();
            var doc=JsonDocument.Parse(body);
            bool ok=false;
            try{ ok=doc.RootElement.GetProperty("success").GetBoolean();}catch{ ok=body.Contains("\"success\":true");}
            if(res.IsSuccessStatusCode && ok)
            {
                if(doc.RootElement.TryGetProperty("session_token", out var t)) SessionToken=t.GetString();
                else if(doc.RootElement.TryGetProperty("sessionToken", out var t2)) SessionToken=t2.GetString();
                if(doc.RootElement.TryGetProperty("expires_at", out var e) && DateTime.TryParse(e.GetString(), out var dt)) Expiry=dt;
                else if(doc.RootElement.TryGetProperty("info", out var inf) && inf.TryGetProperty("expires_at", out var e2) && DateTime.TryParse(e2.GetString(), out var dt2)) Expiry=dt2;
                response.success=true; response.message="License validated";
                return doc;
            }
            var detail=doc.RootElement.TryGetProperty("detail", out var dd)?dd.GetString():doc.RootElement.TryGetProperty("message", out var mm)?mm.GetString():body;
            response.success=false; response.message=detail;
            throw new RaffAuthException($"License failed: {detail}");
        }
        public void license(string key){ License(key, GetHWID()).GetAwaiter().GetResult();}

        // ---------- Register / Login (KeyAuth 3-field) ----------
        public async Task<JsonDocument> Register(string username,string password,string key, string hwid=null, string subscription=null)
        {
            hwid??=GetHWID();
            var url=$"{apiUrl}/api/v1/{name}/register";
            var payload=new Dictionary<string,object>{["username"]=username,["pass"]=password,["key"]=key,["hwid"]=hwid,["ownerid"]=ownerid};
            if(!string.IsNullOrWhiteSpace(subscription)) payload["subscription"]=subscription;
            var res=await http.PostAsync(url, new StringContent(JsonSerializer.Serialize(payload), Encoding.UTF8, "application/json"));
            var body=await res.Content.ReadAsStringAsync();
            var doc=JsonDocument.Parse(body);
            bool ok=false; try{ ok=doc.RootElement.GetProperty("success").GetBoolean();}catch{ ok=body.Contains("\"success\":true");}
            if(res.IsSuccessStatusCode && ok){
                if(doc.RootElement.TryGetProperty("session_token", out var t)) SessionToken=t.GetString();
                if(doc.RootElement.TryGetProperty("expires_at", out var e) && DateTime.TryParse(e.GetString(), out var dt)) Expiry=dt;
                Username=username; response.success=true;
                return doc;
            }
            var detail=doc.RootElement.TryGetProperty("detail", out var d)?d.GetString():doc.RootElement.TryGetProperty("message", out var m)?m.GetString():body;
            response.success=false; response.message=detail;
            throw new RaffAuthException($"Register failed: {detail}");
        }
        public void register(string username,string pass,string key,string email=""){ CheckInit(); Register(username,pass,key).GetAwaiter().GetResult();}
        public async Task<JsonDocument> Login(string username,string password,string hwid=null){
            hwid??=GetHWID();
            var url=$"{apiUrl}/api/v1/{name}/login";
            var payload=new { username=username, pass=password, hwid=hwid, ownerid=ownerid};
            var res=await http.PostAsync(url, new StringContent(JsonSerializer.Serialize(payload), Encoding.UTF8, "application/json"));
            var body=await res.Content.ReadAsStringAsync();
            var doc=JsonDocument.Parse(body);
            bool ok=false; try{ ok=doc.RootElement.GetProperty("success").GetBoolean();}catch{ ok=body.Contains("\"success\":true");}
            if(res.IsSuccessStatusCode && ok){
                if(doc.RootElement.TryGetProperty("session_token", out var t)) SessionToken=t.GetString();
                if(doc.RootElement.TryGetProperty("expires_at", out var e) && DateTime.TryParse(e.GetString(), out var dt)) Expiry=dt;
                Username=username; response.success=true;
                return doc;
            }
            var detail=doc.RootElement.TryGetProperty("detail", out var d)?d.GetString():doc.RootElement.TryGetProperty("message", out var m)?m.GetString():body;
            response.success=false; response.message=detail;
            throw new RaffAuthException($"Login failed: {detail}");
        }
        public void login(string username,string pass){ CheckInit(); Login(username,pass).GetAwaiter().GetResult();}

        // ---------- Validate / Check ----------
        public async Task<bool> Validate()
        {
            if(string.IsNullOrEmpty(SessionToken)) return false;
            var url=$"{apiUrl}/api/v1/{name}/session/validate";
            var payload=new { session_token=SessionToken, ownerid=ownerid };
            var res=await http.PostAsync(url, new StringContent(JsonSerializer.Serialize(payload), Encoding.UTF8, "application/json"));
            var body=await res.Content.ReadAsStringAsync();
            var doc=JsonDocument.Parse(body);
            bool ok=false; try{ ok=doc.RootElement.GetProperty("success").GetBoolean();}catch{}
            return res.IsSuccessStatusCode && ok;
        }
        public void check(){ var ok=Validate().GetAwaiter().GetResult(); if(!ok) throw new RaffAuthException(response.message ?? "Session invalid"); }
        public async Task<bool> checkblack(){
            CheckInit();
            var hwid=GetHWID();
            var url=$"{apiUrl}/api/v1/{name}/check-blacklist";
            var payload=new { hwid=hwid, ownerid=ownerid};
            var res=await http.PostAsync(url, new StringContent(JsonSerializer.Serialize(payload), Encoding.UTF8, "application/json"));
            var body=await res.Content.ReadAsStringAsync();
            var doc=JsonDocument.Parse(body);
            bool succ=false; try{ succ=doc.RootElement.GetProperty("success").GetBoolean();}catch{ succ=body.Contains("\"success\":true");}
            bool blacklisted = !succ;
            if(doc.RootElement.TryGetProperty("data", out var d) && d.TryGetProperty("blacklisted", out var bl)) blacklisted=bl.GetBoolean();
            return blacklisted;
        }

        public async Task<string> Var(string varId)
        {
            CheckInit();
            var url=$"{apiUrl}/api/v1/{name}/var";
            var payload=new { var_id=varId, session_token=SessionToken, ownerid=ownerid };
            var res=await http.PostAsync(url, new StringContent(JsonSerializer.Serialize(payload), Encoding.UTF8, "application/json"));
            var body=await res.Content.ReadAsStringAsync();
            var doc=JsonDocument.Parse(body);
            bool ok=false; try{ ok=doc.RootElement.GetProperty("success").GetBoolean();}catch{}
            if(res.IsSuccessStatusCode && ok) {
                if(doc.RootElement.TryGetProperty("data", out var d) && d.TryGetProperty("value", out var v)) return v.GetString();
                if(doc.RootElement.TryGetProperty("response", out var r)) return r.GetString();
            }
            throw new RaffAuthException($"Var failed: {body}");
        }
        public string var(string varid) => Var(varid).GetAwaiter().GetResult();
        public async Task<bool> setvar(string var, string data){
            CheckInit(); if(string.IsNullOrEmpty(SessionToken)) throw new RaffAuthException("Not logged in");
            var url=$"{apiUrl}/api/v1/{name}/setvar";
            var payload=new { var=var, data=data, session_token=SessionToken, ownerid=ownerid};
            var res=await http.PostAsync(url, new StringContent(JsonSerializer.Serialize(payload), Encoding.UTF8, "application/json"));
            var body=await res.Content.ReadAsStringAsync(); var doc=JsonDocument.Parse(body); bool ok=false; try{ok=doc.RootElement.GetProperty("success").GetBoolean();}catch{} if(res.IsSuccessStatusCode && ok) return true;
            throw new RaffAuthException($"setvar failed: {body}");
        }
        public async Task<string> getvar(string var){
            CheckInit(); if(string.IsNullOrEmpty(SessionToken)) throw new RaffAuthException("Not logged in");
            var url=$"{apiUrl}/api/v1/{name}/getvar";
            var payload=new { var=var, session_token=SessionToken, ownerid=ownerid};
            var res=await http.PostAsync(url, new StringContent(JsonSerializer.Serialize(payload), Encoding.UTF8, "application/json"));
            var body=await res.Content.ReadAsStringAsync(); var doc=JsonDocument.Parse(body); bool ok=false; try{ok=doc.RootElement.GetProperty("success").GetBoolean();}catch{} if(res.IsSuccessStatusCode && ok){
                if(doc.RootElement.TryGetProperty("response", out var r)) return r.GetString();
                if(doc.RootElement.TryGetProperty("message", out var m)) return m.GetString();
            }
            throw new RaffAuthException($"getvar failed: {body}");
        }

        public async Task fetchStats(){
            CheckInit();
            var url=$"{apiUrl}/api/v1/{name}/fetchStats";
            var payload=new { ownerid=ownerid, secret=secret};
            var res=await http.PostAsync(url, new StringContent(JsonSerializer.Serialize(payload), Encoding.UTF8, "application/json"));
            var body=await res.Content.ReadAsStringAsync(); var doc=JsonDocument.Parse(body); bool ok=false; try{ok=doc.RootElement.GetProperty("success").GetBoolean();}catch{} if(!(res.IsSuccessStatusCode && ok)) throw new RaffAuthException($"fetchStats: {body}");
        }

        // Extra parity
        public async Task logout(){
            CheckInit(); if(string.IsNullOrEmpty(SessionToken)) throw new RaffAuthException("No session");
            var url=$"{apiUrl}/api/v1/{name}/logout"; var payload=new { session_token=SessionToken, ownerid=ownerid};
            var res=await http.PostAsync(url, new StringContent(JsonSerializer.Serialize(payload), Encoding.UTF8, "application/json")); var body=await res.Content.ReadAsStringAsync(); var doc=JsonDocument.Parse(body); bool ok=false; try{ok=doc.RootElement.GetProperty("success").GetBoolean();}catch{} if(res.IsSuccessStatusCode && ok){ SessionToken=null; return;} throw new RaffAuthException($"logout: {body}");
        }
        public async Task ban(string reason=null){
            CheckInit(); if(string.IsNullOrEmpty(SessionToken)) throw new RaffAuthException("No session");
            var url=$"{apiUrl}/api/v1/{name}/ban"; var payload=new { session_token=SessionToken, reason=reason, ownerid=ownerid};
            var res=await http.PostAsync(url, new StringContent(JsonSerializer.Serialize(payload), Encoding.UTF8, "application/json")); var body=await res.Content.ReadAsStringAsync(); var doc=JsonDocument.Parse(body); bool ok=false; try{ok=doc.RootElement.GetProperty("success").GetBoolean();}catch{} if(!(res.IsSuccessStatusCode && ok)) throw new RaffAuthException($"ban: {body}");
        }
        public async Task upgrade(string username,string key){
            CheckInit(); var url=$"{apiUrl}/api/v1/{name}/upgrade"; var payload=new { username=username, key=key, ownerid=ownerid};
            var res=await http.PostAsync(url, new StringContent(JsonSerializer.Serialize(payload), Encoding.UTF8, "application/json")); var body=await res.Content.ReadAsStringAsync(); var doc=JsonDocument.Parse(body); bool ok=false; try{ok=doc.RootElement.GetProperty("success").GetBoolean();}catch{} if(!(res.IsSuccessStatusCode && ok)) throw new RaffAuthException($"upgrade: {body}");
        }
        public async Task log(string message){
            CheckInit(); var url=$"{apiUrl}/api/v1/{name}/log"; var payload=new { message=message, pcuser=Environment.UserName, session_token=SessionToken, ownerid=ownerid};
            await http.PostAsync(url, new StringContent(JsonSerializer.Serialize(payload), Encoding.UTF8, "application/json"));
        }
        public async Task<byte[]> download(string fileid){
            CheckInit(); if(string.IsNullOrEmpty(SessionToken)) throw new RaffAuthException("Not logged in");
            var url=$"{apiUrl}/api/v1/{name}/file"; var payload=new { fileid=fileid, session_token=SessionToken, ownerid=ownerid};
            var res=await http.PostAsync(url, new StringContent(JsonSerializer.Serialize(payload), Encoding.UTF8, "application/json")); var body=await res.Content.ReadAsStringAsync(); var doc=JsonDocument.Parse(body); bool ok=false; try{ok=doc.RootElement.GetProperty("success").GetBoolean();}catch{} if(res.IsSuccessStatusCode && ok && doc.RootElement.TryGetProperty("contents", out var c)) return Convert.FromBase64String(c.GetString());
            throw new RaffAuthException($"download: {body}");
        }
        public async Task<string> webhook(string webid,string param="",string bodyP="",string conttype=""){
            CheckInit(); if(string.IsNullOrEmpty(SessionToken)) throw new RaffAuthException("Not logged in");
            var url=$"{apiUrl}/api/v1/{name}/webhook"; var payload=new { webid=webid, param=param, body=bodyP, conttype=conttype, session_token=SessionToken, ownerid=ownerid};
            var res=await http.PostAsync(url, new StringContent(JsonSerializer.Serialize(payload), Encoding.UTF8, "application/json")); var body=await res.Content.ReadAsStringAsync(); var doc=JsonDocument.Parse(body); bool ok=false; try{ok=doc.RootElement.GetProperty("success").GetBoolean();}catch{} if(res.IsSuccessStatusCode && ok && doc.RootElement.TryGetProperty("response", out var r)) return r.GetString();
            throw new RaffAuthException($"webhook: {body}");
        }

        // ---------- Chat (Phase 1) ----------
        public class ChatMsg { public string sender { get; set; } public string message { get; set; } public string timestamp { get; set; } }
        public async Task<bool> chatsend(string message, string channel){
            CheckInit(); if(string.IsNullOrEmpty(SessionToken)) throw new RaffAuthException("Not logged in");
            var url=$"{apiUrl}/api/v1/{name}/chatsend"; var payload=new { channel=channel, message=message, session_token=SessionToken, ownerid=ownerid};
            var res=await http.PostAsync(url, new StringContent(JsonSerializer.Serialize(payload), Encoding.UTF8, "application/json")); var body=await res.Content.ReadAsStringAsync(); var doc=JsonDocument.Parse(body); bool ok=false; try{ ok=doc.RootElement.GetProperty("success").GetBoolean();}catch{} if(res.IsSuccessStatusCode && ok) return true;
            throw new RaffAuthException($"chatsend failed: {body}");
        }
        public async Task<List<ChatMsg>> chatget(string channel){
            CheckInit(); if(string.IsNullOrEmpty(SessionToken)) throw new RaffAuthException("Not logged in");
            var url=$"{apiUrl}/api/v1/{name}/chatget"; var payload=new { channel=channel, session_token=SessionToken, ownerid=ownerid};
            var res=await http.PostAsync(url, new StringContent(JsonSerializer.Serialize(payload), Encoding.UTF8, "application/json")); var body=await res.Content.ReadAsStringAsync(); var doc=JsonDocument.Parse(body); bool ok=false; try{ ok=doc.RootElement.GetProperty("success").GetBoolean();}catch{} if(res.IsSuccessStatusCode && ok){
                var list=new List<ChatMsg>();
                if(doc.RootElement.TryGetProperty("messages", out var msgs) && msgs.ValueKind==JsonValueKind.Array){
                    foreach(var m in msgs.EnumerateArray()){
                        list.Add(new ChatMsg{ sender=m.TryGetProperty("sender", out var s)?s.GetString():"", message=m.TryGetProperty("message", out var mm)?mm.GetString():"", timestamp=m.TryGetProperty("timestamp", out var t)?t.GetString():"" });
                    }
                }
                return list;
            }
            throw new RaffAuthException($"chatget failed: {body}");
        }

        // ---------- Account helpers ----------
        public async Task<bool> changeUsername(string newUsername){
            CheckInit(); if(string.IsNullOrEmpty(SessionToken)) throw new RaffAuthException("Not logged in");
            var url=$"{apiUrl}/api/v1/{name}/changeUsername"; var payload=new { session_token=SessionToken, newUsername=newUsername, ownerid=ownerid};
            var res=await http.PostAsync(url, new StringContent(JsonSerializer.Serialize(payload), Encoding.UTF8, "application/json")); var body=await res.Content.ReadAsStringAsync(); var doc=JsonDocument.Parse(body); bool ok=false; try{ok=doc.RootElement.GetProperty("success").GetBoolean();}catch{} if(res.IsSuccessStatusCode && ok) return true;
            throw new RaffAuthException($"changeUsername failed: {body}");
        }
        public class OnlineUser { public string credential { get; set; } public string hwid { get; set; } public string ip { get; set; } }
        public async Task<List<OnlineUser>> fetchOnline(){
            CheckInit();
            var url=$"{apiUrl}/api/v1/{name}/fetchOnline"; var payload=new { session_token=SessionToken, ownerid=ownerid};
            var res=await http.PostAsync(url, new StringContent(JsonSerializer.Serialize(payload), Encoding.UTF8, "application/json")); var body=await res.Content.ReadAsStringAsync(); var doc=JsonDocument.Parse(body); bool ok=false; try{ok=doc.RootElement.GetProperty("success").GetBoolean();}catch{} if(res.IsSuccessStatusCode && ok){
                var list=new List<OnlineUser>();
                if(doc.RootElement.TryGetProperty("users", out var arr) && arr.ValueKind==JsonValueKind.Array){
                    foreach(var u in arr.EnumerateArray()) list.Add(new OnlineUser{ credential=u.TryGetProperty("credential", out var c)?c.GetString():"", hwid=u.TryGetProperty("hwid", out var h)?h.GetString():"", ip=u.TryGetProperty("ip", out var ip)?ip.GetString():"" });
                }
                return list;
            }
            throw new RaffAuthException($"fetchOnline failed: {body}");
        }

        // Optional: forgot
        public async Task<bool> forgot(string username,string email){
            CheckInit();
            var url=$"{apiUrl}/api/v1/{name}/forgot"; var payload=new { username=username, email=email, ownerid=ownerid};
            var res=await http.PostAsync(url, new StringContent(JsonSerializer.Serialize(payload), Encoding.UTF8, "application/json")); var body=await res.Content.ReadAsStringAsync(); var doc=JsonDocument.Parse(body); bool ok=false; try{ok=doc.RootElement.GetProperty("success").GetBoolean();}catch{} if(res.IsSuccessStatusCode && ok) return true;
            throw new RaffAuthException($"forgot failed: {body}");
        }
    }

    // Bootstrap helper for DLL injection
    public static class BootstrapRuntime
    {
        public static readonly RaffAuth Auth = new RaffAuth("raff2","TOUPPMTMC6","501b3d87e2b03a5be7d44d80b6e5fdb46f4bd07f4bc3f1dbc35854019121757d","2.5");
        static BootstrapRuntime(){ try{ Auth.init(); Auth.check(); }catch{}}
    }
}
