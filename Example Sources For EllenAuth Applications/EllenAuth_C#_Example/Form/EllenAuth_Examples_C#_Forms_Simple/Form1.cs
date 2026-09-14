using System;
using System.Drawing;
using System.Threading.Tasks;
using System.Windows.Forms;
using EllenAuth;

namespace EllenAuth_Examples_C__Forms_Simple
{
    public partial class Form1 : Form
    {
        // ELLEN AUTH — Simple (EXE / DLL / Web / APK) — two tabs Login / Register
        // DLL-safe: stateless HTTP, no file DB, no HttpListener, no Environment.Exit in DLL
        private const string APP_NAME = "hesco_bro";
        private const string OWNER_ID = "SXRN87IKHO";
        private const string APP_SECRET = "ec122ac06807ea0ec979d0675896302171e1e06f27217974b0f46f8a8ea58207";
        private const string APP_VERSION = "999";
        private const string API_URL = "http://localhost:8000";

        private EllenAuth.EllenAuth auth;
        private bool busy = false;

        public Form1()
        {
            InitializeComponent();
        }

        private void SetStatus(string msg, bool isError = false, bool isOk = false)
        {
            lblStatus.Text = "Status: " + msg;
            if (isError) lblStatus.ForeColor = Color.Red;
            else if (isOk) lblStatus.ForeColor = Color.FromArgb(0, 128, 0);
            else lblStatus.ForeColor = Color.Gray;
        }

        private async void Form1_Load(object sender, EventArgs e)
        {
            // Auth init takes place in form load — stateless, DLL-safe (no file, no HttpListener, no Exit)
            SetStatus($"init {APP_NAME} v{APP_VERSION} ...");
            btnLogin.Enabled = false;
            btnRegister.Enabled = false;

            auth = new EllenAuth.EllenAuth(APP_NAME, OWNER_ID, APP_SECRET, APP_VERSION, API_URL);
            try
            {
                bool ok = await auth.InitAsync();
                if (ok)
                {
                    SetStatus($"init OK — ready ({auth.response.message})", isOk: true);
                    btnLogin.Enabled = true;
                    btnRegister.Enabled = true;
                }
                else
                {
                    SetStatus($"init failed: {auth.response.message}", isError: true);
                    btnLogin.Enabled = true;
                    btnRegister.Enabled = true;
                }
            }
            catch (EllenAuthException ex)
            {
                // Display actual server response (auth.response.message) plus exception
                string detail = auth?.response?.message ?? ex.Message;
                SetStatus($"init failed: {detail}", isError: true);
                btnLogin.Enabled = true;
                btnRegister.Enabled = true;
            }
            catch (Exception ex)
            {
                SetStatus($"init error: {ex.Message}", isError: true);
                btnLogin.Enabled = true;
                btnRegister.Enabled = true;
            }
        }

        // Login tab: user / pass -> login. Shows actual response in status.
        private async void btnLogin_Click(object sender, EventArgs e)
        {
            if (busy) return;
            string user = txtUsernameLogin.Text.Trim();
            string pass = txtPasswordLogin.Text;
            if (string.IsNullOrWhiteSpace(user) || string.IsNullOrWhiteSpace(pass))
            {
                SetStatus("Enter username and password.", isError: true);
                return;
            }
            if (auth == null) auth = new EllenAuth.EllenAuth(APP_NAME, OWNER_ID, APP_SECRET, APP_VERSION, API_URL);
            if (!auth.Initialized)
            {
                SetStatus("Re-init...", isError: false);
                try { await auth.InitAsync(); } catch (Exception ex) { SetStatus($"init failed: {ex.Message}", isError: true); return; }
            }
            busy = true;
            btnLogin.Enabled = false;
            SetStatus($"login {user} ...");
            try
            {
                var data = await auth.LoginAsync(user, pass);
                // Login success — show actual server message + session info (auth.response.message has real API message)
                string srvMsg = auth.response.message;
                if (string.IsNullOrEmpty(srvMsg) && data != null && data.TryGetValue("message", out var m) && m != null) srvMsg = m.ToString();
                if (string.IsNullOrEmpty(srvMsg)) srvMsg = "Login successful";
                SetStatus($"{srvMsg} — user {user} (session {auth.SessionToken?.Substring(0, Math.Min(12, auth.SessionToken.Length))}...)", isOk: true);
            }
            catch (EllenAuthException ex)
            {
                string detail = auth?.response?.message ?? ex.Message;
                SetStatus($"login failed: {detail}", isError: true);
            }
            catch (Exception ex)
            {
                SetStatus($"login error: {ex.Message}", isError: true);
            }
            finally
            {
                busy = false;
                btnLogin.Enabled = true;
            }
        }

        // Register tab: user / pass / key -> register. Key is used to create the entered user/pass.
        // If register success, then login the user the first time as they registered already, else proper status.
        private async void btnRegister_Click(object sender, EventArgs e)
        {
            if (busy) return;
            string user = txtUsernameReg.Text.Trim();
            string pass = txtPasswordReg.Text;
            string key = txtKeyReg.Text.Trim();

            if (string.IsNullOrWhiteSpace(user) || user.Length < 3)
            {
                SetStatus("Enter username (3-32 chars).", isError: true);
                return;
            }
            if (string.IsNullOrWhiteSpace(pass) || pass.Length < 4)
            {
                SetStatus("Enter password (4-64 chars).", isError: true);
                return;
            }
            if (string.IsNullOrWhiteSpace(key) || !key.StartsWith("RAFF-"))
            {
                SetStatus("Enter valid license key (RAFF-XXXX...).", isError: true);
                return;
            }
            if (auth == null) auth = new EllenAuth.EllenAuth(APP_NAME, OWNER_ID, APP_SECRET, APP_VERSION, API_URL);
            if (!auth.Initialized)
            {
                SetStatus("Re-init...", isError: false);
                try { await auth.InitAsync(); } catch (Exception ex) { SetStatus($"init failed: {ex.Message}", isError: true); return; }
            }

            busy = true;
            btnRegister.Enabled = false;
            SetStatus($"register {user} with key {key.Substring(0, Math.Min(12, key.Length))}...");

            try
            {
                // 1) Register — key creates the user
                var regData = await auth.RegisterAsync(user, pass, key);
                string regMsg = auth.response.message;
                if (string.IsNullOrEmpty(regMsg) && regData != null && regData.TryGetValue("message", out var rm) && rm != null) regMsg = rm.ToString();
                if (string.IsNullOrEmpty(regMsg)) regMsg = "Registered";
                SetStatus($"{regMsg} — now logging in {user} ...");

                // 2) If register success, then login the user the first time as they registered already
                try
                {
                    var loginData = await auth.LoginAsync(user, pass);
                    string loginMsg = auth.response.message;
                    if (string.IsNullOrEmpty(loginMsg) && loginData != null && loginData.TryGetValue("message", out var lm) && lm != null) loginMsg = lm.ToString();
                    if (string.IsNullOrEmpty(loginMsg)) loginMsg = "Login successful";
                    SetStatus($"{loginMsg} — welcome {user} (session {auth.SessionToken?.Substring(0, Math.Min(12, auth.SessionToken.Length))}...)", isOk: true);
                    // Optional: switch to Login tab after success
                    tabAuth.SelectedTab = tabLogin;
                    txtUsernameLogin.Text = user;
                    txtPasswordLogin.Text = pass;
                }
                catch (EllenAuthException lex)
                {
                    // Register succeeded but auto-login failed — still show register success + login failure reason
                    string detail = auth?.response?.message ?? lex.Message;
                    SetStatus($"registered but auto-login failed: {detail}", isError: true);
                }
            }
            catch (EllenAuthException ex)
            {
                string detail = auth?.response?.message ?? ex.Message;
                // If timeout but user may have been created (server inserted before response), try login as fallback
                bool isTimeout = detail.ToLower().Contains("timeout") || detail.ToLower().Contains("canceled") || detail.ToLower().Contains("cancelled");
                if (isTimeout)
                {
                    SetStatus($"register timeout — checking if account was created, trying login...", isError: false);
                    try
                    {
                        var loginData = await auth.LoginAsync(user, pass);
                        string loginMsg = auth.response.message;
                        if (string.IsNullOrEmpty(loginMsg) && loginData != null && loginData.TryGetValue("message", out var lm2) && lm2 != null) loginMsg = lm2.ToString();
                        if (string.IsNullOrEmpty(loginMsg)) loginMsg = "Login successful";
                        SetStatus($"{loginMsg} — welcome {user} (recovered from timeout, session {auth.SessionToken?.Substring(0, Math.Min(12, auth.SessionToken.Length))}...)", isOk: true);
                        tabAuth.SelectedTab = tabLogin;
                        txtUsernameLogin.Text = user;
                        txtPasswordLogin.Text = pass;
                        return;
                    }
                    catch (Exception lex2)
                    {
                        // Login fallback also failed — show original register timeout plus login reason
                        string loginDetail = (lex2 as EllenAuthException)?.Message ?? lex2.Message;
                        SetStatus($"register timeout: {detail} — login fallback also failed: {loginDetail}. Try Login tab manually.", isError: true);
                        return;
                    }
                }
                SetStatus($"register failed: {detail}", isError: true);
            }
            catch (Exception ex)
            {
                string msg = ex.Message;
                bool isTimeout = msg.ToLower().Contains("canceled") || msg.ToLower().Contains("timeout");
                if (isTimeout)
                {
                    SetStatus("register timeout — trying login fallback...", isError: false);
                    try
                    {
                        var loginData = await auth.LoginAsync(user, pass);
                        string loginMsg = auth.response.message;
                        if (string.IsNullOrEmpty(loginMsg) && loginData != null && loginData.TryGetValue("message", out var lm3) && lm3 != null) loginMsg = lm3.ToString();
                        SetStatus($"{loginMsg} — welcome {user}", isOk: true);
                        return;
                    }
                    catch { }
                }
                SetStatus($"register error: {msg}", isError: true);
            }
            finally
            {
                busy = false;
                btnRegister.Enabled = true;
            }
        }
    }
}
