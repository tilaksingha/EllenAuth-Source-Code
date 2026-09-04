// RAFF AUTH — C# DLL Example (Class Library)
// Target: WITHIN windows apps: dll
// Build: dotnet new classlib -n RaffAuthLib && add RaffAuth.cs
/*
using System.Threading.Tasks;
using RaffAuthSDK;

namespace RaffAuthLib
{
    public static class RaffAuthDll
    {
        private static RaffAuth _auth;
        public static async Task<bool> Init(string name, string ownerid, string secret, string version, string apiUrl)
        {
            _auth = new RaffAuth(name, ownerid, secret, version, apiUrl);
            await _auth.Init();
            return _auth.Initialized;
        }
        // Called by host EXE after Init
        public static async Task<bool> Authenticate(string licenseKey, string hwid = null)
        {
            if (_auth == null) throw new System.Exception("Call Init first");
            await _auth.License(licenseKey, hwid);
            return await _auth.Validate();
        }
        public static async Task<bool> Validate() => _auth != null && await _auth.Validate();
        public static async Task<string> GetVar(string varId) => await _auth.Var(varId);
    }
}
// Host EXE usage:
// await RaffAuthLib.RaffAuthDll.Init("MyApp","ownerid","secret","1.0","http://localhost:8000");
// bool ok = await RaffAuthDll.Authenticate("RAFF-XXXX-...");
// if (!ok) Environment.Exit(1);
*/
