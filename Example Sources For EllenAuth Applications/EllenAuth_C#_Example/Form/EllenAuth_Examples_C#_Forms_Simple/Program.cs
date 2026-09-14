using System;
using System.Windows.Forms;
using EllenAuth;

namespace EllenAuth_Examples_C__Forms_Simple
{
    // -----------------------------------------------------------------
    // ELLEN AUTH — Universal Entry (EXE + DLL + Web)
    // EXE:  Main() standalone -> BootstrapRuntime.Auth.init() implicit via Form1_Load
    // DLL:  Load() exported via DNNE / DllExport -> same BootstrapRuntime static ctor works
    //        where most auths fail (they assume EXE). ELLEN AUTH is stateless HTTP:
    //        - no AppContext.BaseDirectory file DB next to EXE (host dir != Cax.dll dir when injected)
    //        - no Environment.Exit(0) in DLL (host HD-Player.exe stays alive)
    //        - no HttpListener (needs URLACL)
    //        - no GetEntryAssembly().Location hash (use Process.MainModule.FileName host hash if needed)
    // See AotForms/CAX.csproj:4 OutputType=Library + PublishAot + DNNE, and AotForms/Program.cs:36-40 for pattern.
    // -----------------------------------------------------------------
    internal static class Program
    {
        /// <summary>
        /// Main for EXE distribution (Costura.Fody makes single EXE — bin/Release/EllenAuth_Examples_C#_Forms_Simple.exe is all you ship).
        /// No extra DLLs: Costura embeds managed refs into EXE (see FodyWeavers.xml). Just ship the .exe.
        /// </summary>
        [STAThread]
        static void Main()
        {
            // Ensure we catch any startup crash and show it — important for distributed SDK where user may double-click and see nothing
            AppDomain.CurrentDomain.UnhandledException += (s, e) =>
            {
                try
                {
                    string log = System.IO.Path.Combine(System.IO.Path.GetTempPath(), "EllenAuth_Crash.log");
                    System.IO.File.AppendAllText(log, DateTime.Now + " Unhandled: " + e.ExceptionObject + Environment.NewLine);
                    MessageBox.Show(e.ExceptionObject.ToString(), "ELLEN AUTH — Crash", MessageBoxButtons.OK, MessageBoxIcon.Error);
                }
                catch { }
            };
            Application.ThreadException += (s, e) =>
            {
                try
                {
                    string log = System.IO.Path.Combine(System.IO.Path.GetTempPath(), "EllenAuth_Crash.log");
                    System.IO.File.AppendAllText(log, DateTime.Now + " Thread: " + e.Exception + Environment.NewLine);
                    MessageBox.Show(e.Exception.ToString(), "ELLEN AUTH — Thread Crash", MessageBoxButtons.OK, MessageBoxIcon.Error);
                }
                catch { }
            };
            Application.SetUnhandledExceptionMode(UnhandledExceptionMode.CatchException);

            // DLL-safe: set library mode false for EXE so error handling may show dialogs (not kill host)
            EllenAuth.EllenAuth.IsLibraryMode = false;
            EllenAuth.EllenAuth.KillHostOnError = false;

            try
            {
                Application.EnableVisualStyles();
                Application.SetCompatibleTextRenderingDefault(false);
                // Ensure form shows even if EllenAuth.cs static ctor fire-and-forget init fails
                Application.Run(new Form1());
            }
            catch (Exception ex)
            {
                try
                {
                    string log = System.IO.Path.Combine(System.IO.Path.GetTempPath(), "EllenAuth_Crash.log");
                    System.IO.File.AppendAllText(log, DateTime.Now + " Main: " + ex + Environment.NewLine);
                }
                catch { }
                MessageBox.Show(ex.ToString(), "ELLEN AUTH — Startup failed", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
        }
    }

    // Example DLL entry for injected usage:
    // Build a Class Library variant (or use DNNE) and export this; host calls Load(pVM).
    // For .NET Framework 4.8, use RGiesecke.DllExport or DNNE; for .NET 6+ use [UnmanagedCallersOnly].
    // This mirrors AotForms/Program.cs:36-40 pattern — unified InitializeApp(pVM) handles both pVM!=0 (DLL) vs 0 (EXE).
    //
    // Example .NET 6+ (uncomment when targeting net6.0/net8.0):
    // public static class DllMain
    // {
    //     [System.Runtime.InteropServices.UnmanagedCallersOnly(EntryPoint = "Load")]
    //     public static void Load(System.IntPtr pVM)
    //     {
    //         EllenAuth.EllenAuth.IsLibraryMode = true; // don't kill host on error
    //         // stateless init still works inside injected process — no file DB
    //         try { BootstrapRuntime.Auth.init(); BootstrapRuntime.Auth.check(); } catch { }
    //         // Continue with your injected logic / overlay (ImGui Render.cs:102 DrawEmbeddedLoginPanel vs DrawLoginGateMessage)
    //     }
    // }
}
