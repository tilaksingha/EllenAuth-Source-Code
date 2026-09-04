// RAFF AUTH — C# EXE Example (Windows executable)
// Target: WITHIN windows apps and executables: exe
// Spec: name, ownerid, secret, version
// Build: dotnet new console && add RaffAuth.cs && dotnet run
/*
using System;
using System.Threading.Tasks;
using RaffAuthSDK;

class Program
{
    static async Task Main()
    {
        var auth = new RaffAuth(
            name: "MyApp",
            ownerid: "123456789012345678", // Discord ID from /app-create
            secret: "paste_secret_64_hex",
            version: "1.0",
            apiUrl: "http://localhost:8000" // or https://api.yourdomain.com
        );
        try { await auth.Init(); Console.WriteLine("[RAFF] Init OK"); }
        catch (RaffAuthException ex) { Console.WriteLine($"Init failed: {ex.Message}"); return; }

        Console.Write("Enter license RAFF-XXXX-XXXX-XXXX-XXXX: ");
        string key = Console.ReadLine()?.Trim();
        try
        {
            var res = await auth.License(key);
            Console.WriteLine($"[RAFF] License OK: {res.RootElement.GetProperty("message").GetString()}");
            Console.WriteLine($"Session {auth.SessionToken?.Substring(0,12)} validated={await auth.Validate()}");
            // string invite = await auth.Var("discord_invite");
        }
        catch (RaffAuthException ex) { Console.WriteLine($"Auth failed: {ex.Message}"); Environment.Exit(1); }

        Console.WriteLine("[RAFF] Access granted - run protected EXE code here");
        Console.ReadKey();
    }
}
*/
