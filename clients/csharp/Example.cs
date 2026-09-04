// Example usage for EXE / DLL
/*
using System;
using System.Threading.Tasks;
using RaffAuthSDK;

class Program
{
    static async Task Main()
    {
        var auth = new RaffAuth("MyApp", "your_secret_here", "1.0", "http://localhost:8000");

        try {
            await auth.Init();
            Console.WriteLine("[+] Initialized");
        } catch (RaffAuthException ex) {
            Console.WriteLine($"[-] Init failed: {ex.Message}");
            return;
        }

        try {
            var res = await auth.License("RAFF-XXXX-XXXX-XXXX-XXXX");
            Console.WriteLine($"[+] License valid: {res.RootElement.GetProperty("message").GetString()}");
            Console.WriteLine($"    Session: {auth.SessionToken?.Substring(0,16)}...");
            Console.WriteLine($"    Valid: {await auth.ValidateSession()}");

            // Fetch remote var (e.g., latest version check)
            // string invite = await auth.Var("discord_invite");
        } catch (RaffAuthException ex) {
            Console.WriteLine($"[-] Auth failed: {ex.Message}");
            // For EXE: Environment.Exit(1);
            // For DLL: return false to caller
        }
    }
}
*/

// For Class Library (DLL) - expose static wrapper:
// public static class AuthWrapper {
//     private static RaffAuth _auth = new RaffAuth("MyApp", "secret", "1.0", "https://api.yourdomain.com");
//     public static async Task<bool> Authenticate(string key) {
//         await _auth.Init();
//         await _auth.License(key);
//         return _auth.SessionToken != null;
//     }
// }
