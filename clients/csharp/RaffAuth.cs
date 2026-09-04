/*
 * RAFF AUTH — C# SDK (rewritten from scratch, KeyAuth-style)
 * Spec: new RaffAuth(name, ownerid, secret, version, api_url)
 * Targets: EXE (Windows app), DLL (Class Library), Web (ASP.NET localhost/website)
 * Requires: .NET 6+ (System.Net.Http + System.Text.Json)
 */
using System;
using System.Net.Http;
using System.Text;
using System.Text.Json;
using System.Threading.Tasks;
using System.Security.Cryptography;

namespace RaffAuthSDK
{
    public class RaffAuthException : Exception { public RaffAuthException(string m) : base(m) {} }

    public class RaffAuth
    {
        private readonly string name, ownerid, secret, version, apiUrl;
        private readonly HttpClient http;
        public string SessionToken { get; private set; }
        public bool Initialized { get; private set; }
        public RaffAuth(string name, string ownerid, string secret, string version = "1.0", string apiUrl = "http://localhost:8000")
        {
            this.name=name; this.ownerid=ownerid; this.secret=secret; this.version=version; this.apiUrl=apiUrl.TrimEnd('/');
            this.http=new HttpClient();
            if(!string.IsNullOrEmpty(secret)) http.DefaultRequestHeaders.Add("X-App-Secret", secret);
            if(!string.IsNullOrEmpty(ownerid)) http.DefaultRequestHeaders.Add("X-Owner-Id", ownerid);
        }
        public static string GetHWID()
        {
            // KeyAuth.cs original: WindowsIdentity.GetCurrent().User.Value (SID like S-1-5-21-...)
            // We try that first; fallback to hash for non-Windows
            try {
                var sid = System.Security.Principal.WindowsIdentity.GetCurrent()?.User?.Value;
                if (!string.IsNullOrEmpty(sid)) return sid; // raw SID, stored as-is in license hwid
            } catch {}
            string raw=Environment.MachineName+Environment.ProcessorCount+Environment.UserName;
            using var sha=SHA256.Create();
            var h=sha.ComputeHash(Encoding.UTF8.GetBytes(raw));
            return BitConverter.ToString(h).Replace("-","").Substring(0,32).ToLower();
        }
        public async Task<bool> Init()
        {
            var url=$"{apiUrl}/api/v1/{name}/init";
            var payload=new { version=version, secret=secret };
            var res=await http.PostAsync(url, new StringContent(JsonSerializer.Serialize(payload), Encoding.UTF8, "application/json"));
            var body=await res.Content.ReadAsStringAsync();
            using var doc=JsonDocument.Parse(body);
            if(res.IsSuccessStatusCode && doc.RootElement.GetProperty("success").GetBoolean()){ Initialized=true; return true; }
            var msg=doc.RootElement.TryGetProperty("message", out var m)?m.GetString():body;
            throw new RaffAuthException($"Init failed: {msg}");
        }
        public async Task<JsonDocument> License(string key, string hwid=null)
        {
            hwid??=GetHWID();
            var url=$"{apiUrl}/api/v1/{name}/license";
            var payload=new { key=key, hwid=hwid, version=version };
            var res=await http.PostAsync(url, new StringContent(JsonSerializer.Serialize(payload), Encoding.UTF8, "application/json"));
            var body=await res.Content.ReadAsStringAsync();
            var doc=JsonDocument.Parse(body);
            if(res.IsSuccessStatusCode && doc.RootElement.GetProperty("success").GetBoolean())
            {
                if(doc.RootElement.TryGetProperty("session_token", out var t)) SessionToken=t.GetString();
                return doc;
            }
            var detail=doc.RootElement.TryGetProperty("detail", out var d)?d.GetString():doc.RootElement.TryGetProperty("message", out var mm)?mm.GetString():body;
            throw new RaffAuthException($"License failed: {detail}");
        }
        public async Task<string> Var(string varId)
        {
            var url=$"{apiUrl}/api/v1/{name}/var";
            var payload=new { var_id=varId, session_token=SessionToken };
            var res=await http.PostAsync(url, new StringContent(JsonSerializer.Serialize(payload), Encoding.UTF8, "application/json"));
            var body=await res.Content.ReadAsStringAsync();
            var doc=JsonDocument.Parse(body);
            if(res.IsSuccessStatusCode && doc.RootElement.GetProperty("success").GetBoolean()) return doc.RootElement.GetProperty("data").GetProperty("value").GetString();
            throw new RaffAuthException($"Var failed: {body}");
        }
        public async Task<bool> Validate()
        {
            if(string.IsNullOrEmpty(SessionToken)) return false;
            var url=$"{apiUrl}/api/v1/{name}/session/validate";
            var payload=new { session_token=SessionToken };
            var res=await http.PostAsync(url, new StringContent(JsonSerializer.Serialize(payload), Encoding.UTF8, "application/json"));
            var body=await res.Content.ReadAsStringAsync();
            var doc=JsonDocument.Parse(body);
            return res.IsSuccessStatusCode && doc.RootElement.GetProperty("success").GetBoolean();
        }
    }
}
