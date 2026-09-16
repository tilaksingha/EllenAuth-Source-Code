// ELLEN AUTH — DLL / Web / APK usage example (mirrors KeyAuth AotForms pattern, but for EllenAuth)
// This file documents how the same EllenAuth.cs works inside a DLL injected process, an EXE, a website backend, or APK.
// No extra setup needed — DLL-safe because EllenAuth is stateless HTTP (no license.dat next to EXE, no HttpListener, no Environment.Exit).
/*
using System.Threading.Tasks;
using EllenAuth;

namespace EllenAuthDllExample
{
    // ---------- Option A: Direct SDK usage inside DLL (no Form) ----------
    public static class RaffDll
    {
        private static readonly api Auth = new api(
            "raff2",
            "TOUPPMTMC6",
            "501b3d87e2b03a5be7d44d80b6e5fdb46f4bd07f4bc3f1dbc35854019121757d",
            "2.5",
            "http://fi16.bot-hosting.cloud:26139"
        );

        // Called by host (injected) — works whether host is HD-Player.exe or any EXE where most auths fail
        public static async Task<bool> InitializeAsync()
        {
            EllenAuth.EllenAuth.IsLibraryMode = true; // don't call Environment.Exit(0) -> host stays alive
            await Auth.InitAsync(); // stateless, uses Process.MainModule.FileName hash (host EXE) not Assembly.Location
            return Auth.Initialized;
        }

        // KeyAuth-style 3-field register then auto login (like Render.cs Task.Run(()=>Auth.register) then login)
        public static async Task<bool> RegisterAsync(string username, string password, string licence)
        {
            // CheckInit is implicit inside register via CheckInit()
            await Auth.RegisterAsync(username, password, licence);
            return Auth.response.success;
        }

        public static async Task<bool> LoginAsync(string username, string password)
        {
            await Auth.LoginAsync(username, password);
            return Auth.response.success;
        }

        // Also supports license-only flow: api.license(key) == EllenAuth.LicenseAsync(key)
        public static async Task<bool> LicenseAsync(string key)
        {
            await Auth.LicenseAsync(key);
            return Auth.response.success;
        }

        public static bool IsLoggedIn() => Auth.SessionToken != null && Auth.checkblack() == false;
    }

    // ---------- Option B: BootstrapRuntime static ctor (auto init on DLL load) ----------
    // Exactly like AotForms/BootstrapRuntime.cs: static readonly api Auth + static ctor init+check.
    // Works inside DLL injected process where Main() is never called — static ctor runs on first access / on Load().
    public static class BootstrapRuntimeDllExample
    {
        public static readonly api Auth = new api("raff2","TOUPPMTMC6","501b3d87e2b03a5be7d44d80b6e5fdb46f4bd07f4bc3f1dbc35854019121757d","2.5","http://fi16.bot-hosting.cloud:26139");
        static BootstrapRuntimeDllExample()
        {
            EllenAuth.EllenAuth.IsLibraryMode = true;
            try { Auth.init(); Auth.check(); } catch { // DLL stays alive
            }
        }
    }

    // ---------- Option C: Web / APK ----------
    // Same SDK, HWID fallback handles non-Windows:
    //   Web (ASP.NET): GetHWID() falls back to SHA256(MachineName+UserName+Dns) when WindowsIdentity SID unavailable
    //   APK (MAUI/Xamarin): same fallback; pass explicit hwid via LoginAsync(username, pass, hwidOverride) if you have Android ID
    // Just change API_URL to https://api.yourdomain.com and CORS is already * on server (config.py CORS_ORIGINS).

    // ---------- Build notes ----------
    // EXE (WinExe): dotnet build -c Release => bin/Release/EllenAuth_Examples_C#_Forms_Simple.exe (single file thanks to Costura.Fody)
    // DLL (Library): create new Class Library project, copy EllenAuth.cs + this file, set OutputType=Library, add <PackageReference Costura.Fody /> if you want single DLL,
    //                or for AOT injection: PublishAot=true + DNNE (see AotForms/CAX.csproj:9,163) + UnmanagedCallersOnly Load entry.
    // Website: backend C# ASP.NET can reuse same EllenAuth init/login/license calls; frontend JS can call /api/v1/{app}/login directly via fetch (see web/examples/website_proxy.js)
}
*/
