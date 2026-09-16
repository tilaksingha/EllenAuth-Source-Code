using System;
using System.Drawing;
using System.IO;
using System.Threading.Tasks;
using System.Windows.Forms;
using EllenAuth;

namespace EllenAuth_Examples_C__Forms_Simple
{
    public partial class Form1 : Form
    {
        private const string APP_NAME = "raff2";
        private const string OWNER_ID = "TOUPPMTMC6";
        private const string APP_SECRET = "501b3d87e2b03a5be7d44d80b6e5fdb46f4bd07f4bc3f1dbc35854019121757d";
        private const string APP_VERSION = "2.5";
        private const string API_URL = "http://fi16.bot-hosting.cloud:26139";

        private EllenAuth.EllenAuth auth;
        private bool busy = false;

        // Advanced / Seller / Web demo controls (programmatic, keeps Designer clean)
        private TabPage tabAdvanced;
        private Button btnFetchStats, btnValidate, btnCheckBlack, btnExpiryDemo, btnUpgrade, btnForgot, btnLogSend;
        private TextBox txtUpgradeUser, txtUpgradeKey, txtForgotUser, txtForgotEmail, txtLogMsg;

        public Form1() { InitializeComponent(); SetupAdvancedTab(); }

        private void SetStatus(string msg, bool isError = false, bool isOk = false)
        {
            lblStatus.Text = "Status: " + msg;
            if (isError) lblStatus.ForeColor = Color.Red;
            else if (isOk) lblStatus.ForeColor = Color.FromArgb(0, 128, 0);
            else lblStatus.ForeColor = Color.Gray;
        }

        private void UpdateDashboard()
        {
            if (auth == null) return;
            try
            {
                lblDashUsernameVal.Text = auth.user_data?.username ?? "(none)";
                string sub = "—";
                if (auth.user_data?.subscriptions != null && auth.user_data.subscriptions.Count > 0) sub = auth.user_data.subscriptions[0].subscription ?? "default";
                lblDashSubVal.Text = sub;
                lblDashExpiryVal.Text = auth.expirydaysleft("days") + " days";
                lblDashHwidVal.Text = auth.user_data?.hwid ?? EllenAuth.EllenAuth.GetHWID();
                txtDashToken.Text = auth.SessionToken ?? "— not logged in —";
                // also show var result hint
                if (!string.IsNullOrEmpty(auth.response?.message)) lblVarResult.Text = "Result: " + auth.response.message;
            } catch { }
        }

        private void SetupAdvancedTab()
        {
            try
            {
                tabAdvanced = new TabPage() { Text = "Advanced", BackColor = Color.White, Padding = new Padding(8) };
                // Row 1: Stats / Validate / Blacklist / Expiry
                btnFetchStats = new Button() { Text = "Fetch Stats", Location = new Point(10, 12), Size = new Size(96, 24), BackColor = Color.FromArgb(52, 152, 219), ForeColor = Color.White, FlatStyle = FlatStyle.Flat, Font = new Font("Segoe UI", 7f, FontStyle.Bold) };
                btnFetchStats.FlatAppearance.BorderSize = 0; btnFetchStats.Click += btnFetchStats_Click;
                btnValidate = new Button() { Text = "Validate Session", Location = new Point(112, 12), Size = new Size(110, 24), BackColor = Color.FromArgb(39, 174, 96), ForeColor = Color.White, FlatStyle = FlatStyle.Flat, Font = new Font("Segoe UI", 7f, FontStyle.Bold) };
                btnValidate.FlatAppearance.BorderSize = 0; btnValidate.Click += btnValidate_Click;
                btnCheckBlack = new Button() { Text = "Check Blacklist", Location = new Point(228, 12), Size = new Size(108, 24), BackColor = Color.FromArgb(44, 62, 80), ForeColor = Color.White, FlatStyle = FlatStyle.Flat, Font = new Font("Segoe UI", 7f, FontStyle.Bold) };
                btnCheckBlack.FlatAppearance.BorderSize = 0; btnCheckBlack.Click += btnCheckBlack_Click;
                btnExpiryDemo = new Button() { Text = "Expiry (d/h/m)", Location = new Point(342, 12), Size = new Size(96, 24), BackColor = Color.FromArgb(142, 68, 173), ForeColor = Color.White, FlatStyle = FlatStyle.Flat, Font = new Font("Segoe UI", 7f, FontStyle.Bold) };
                btnExpiryDemo.FlatAppearance.BorderSize = 0; btnExpiryDemo.Click += btnExpiryDemo_Click;

                // Row 2: Upgrade — username + key
                var lblUp = new Label() { Text = "Upgrade: username + RAFF-key", Location = new Point(10, 50), Size = new Size(180, 15), Font = new Font("Segoe UI", 7f, FontStyle.Bold), ForeColor = Color.FromArgb(106, 13, 173) };
                txtUpgradeUser = new TextBox() { Location = new Point(10, 66), Size = new Size(120, 23), Font = new Font("Consolas", 8f), Text = "testuser1" };
                txtUpgradeKey = new TextBox() { Location = new Point(136, 66), Size = new Size(200, 23), Font = new Font("Consolas", 7f, FontStyle.Bold), Text = "RAFF-XXXX-XXXX-XXXX-XXXX" };
                btnUpgrade = new Button() { Text = "Upgrade", Location = new Point(342, 66), Size = new Size(96, 23), BackColor = Color.FromArgb(230, 126, 34), ForeColor = Color.White, FlatStyle = FlatStyle.Flat, Font = new Font("Segoe UI", 7f, FontStyle.Bold) };
                btnUpgrade.FlatAppearance.BorderSize = 0; btnUpgrade.Click += btnUpgrade_Click;

                // Row 3: Forgot — username + email
                var lblFg = new Label() { Text = "Forgot (username + email → reset flow)", Location = new Point(10, 100), Size = new Size(220, 15), Font = new Font("Segoe UI", 7f), ForeColor = Color.Gray };
                txtForgotUser = new TextBox() { Location = new Point(10, 116), Size = new Size(120, 23), Font = new Font("Consolas", 8f), Text = "testuser1" };
                txtForgotEmail = new TextBox() { Location = new Point(136, 116), Size = new Size(200, 23), Font = new Font("Consolas", 8f), Text = "user@example.com" };
                btnForgot = new Button() { Text = "Forgot", Location = new Point(342, 116), Size = new Size(96, 23), BackColor = Color.FromArgb(192, 57, 43), ForeColor = Color.White, FlatStyle = FlatStyle.Flat, Font = new Font("Segoe UI", 7f, FontStyle.Bold) };
                btnForgot.FlatAppearance.BorderSize = 0; btnForgot.Click += btnForgot_Click;

                // Row 4: Log — message
                var lblLog = new Label() { Text = "Log (pcuser + message → webhook + DB)", Location = new Point(10, 150), Size = new Size(220, 15), Font = new Font("Segoe UI", 7f), ForeColor = Color.Gray };
                txtLogMsg = new TextBox() { Location = new Point(10, 166), Size = new Size(326, 23), Font = new Font("Consolas", 8f), Text = "hello from WinForms log" };
                btnLogSend = new Button() { Text = "Send Log", Location = new Point(342, 166), Size = new Size(96, 23), BackColor = Color.FromArgb(44, 62, 80), ForeColor = Color.White, FlatStyle = FlatStyle.Flat, Font = new Font("Segoe UI", 7f, FontStyle.Bold) };
                btnLogSend.FlatAppearance.BorderSize = 0; btnLogSend.Click += btnLog_Click;

                // Row 5: Hint
                var lblHint = new Label() { Text = "Live API: http://fi16.bot-hosting.cloud:26139  •  SDK: EllenAuth.cs supports all 22 customer endpoints + seller/web helpers", Location = new Point(10, 200), Size = new Size(430, 30), Font = new Font("Consolas", 6.5f), ForeColor = Color.Gray };

                tabAdvanced.Controls.Add(btnFetchStats); tabAdvanced.Controls.Add(btnValidate); tabAdvanced.Controls.Add(btnCheckBlack); tabAdvanced.Controls.Add(btnExpiryDemo);
                tabAdvanced.Controls.Add(lblUp); tabAdvanced.Controls.Add(txtUpgradeUser); tabAdvanced.Controls.Add(txtUpgradeKey); tabAdvanced.Controls.Add(btnUpgrade);
                tabAdvanced.Controls.Add(lblFg); tabAdvanced.Controls.Add(txtForgotUser); tabAdvanced.Controls.Add(txtForgotEmail); tabAdvanced.Controls.Add(btnForgot);
                tabAdvanced.Controls.Add(lblLog); tabAdvanced.Controls.Add(txtLogMsg); tabAdvanced.Controls.Add(btnLogSend);
                tabAdvanced.Controls.Add(lblHint);
                tabAuth.Controls.Add(tabAdvanced);
                // Also extend Vars tab with live info
                try { Text += $" • {API_URL}"; } catch { }
            } catch { }
        }

        private async void Form1_Load(object sender, EventArgs e)
        {
            SetStatus($"init {APP_NAME} v{APP_VERSION} ...");
            btnLogin.Enabled = false; btnRegister.Enabled = false; if (btnLicenseOnly != null) btnLicenseOnly.Enabled = false;
            auth = new EllenAuth.EllenAuth(APP_NAME, OWNER_ID, APP_SECRET, APP_VERSION, API_URL);
            try
            {
                bool ok = await auth.InitAsync();
                if (ok) { SetStatus($"init OK — ready ({auth.response.message})", isOk: true); }
                else SetStatus($"init failed: {auth.response.message}", isError: true);
            }
            catch (EllenAuthException ex) { SetStatus($"init failed: {auth?.response?.message ?? ex.Message}", isError: true); }
            catch (Exception ex) { SetStatus($"init error: {ex.Message}", isError: true); }
            finally { btnLogin.Enabled = true; btnRegister.Enabled = true; if (btnLicenseOnly != null) btnLicenseOnly.Enabled = true; }
        }

        private async void btnLogin_Click(object sender, EventArgs e)
        {
            if (busy) return;
            string user = txtUsernameLogin.Text.Trim(); string pass = txtPasswordLogin.Text;
            if (string.IsNullOrWhiteSpace(user) || string.IsNullOrWhiteSpace(pass)) { SetStatus("Enter username and password.", isError: true); return; }
            if (auth == null) auth = new EllenAuth.EllenAuth(APP_NAME, OWNER_ID, APP_SECRET, APP_VERSION, API_URL);
            if (!auth.Initialized) { SetStatus("Re-init...", isError: false); try { await auth.InitAsync(); } catch (Exception ex) { SetStatus($"init failed: {ex.Message}", isError: true); return; } }
            busy = true; btnLogin.Enabled = false; SetStatus($"login {user} ...");
            try
            {
                var data = await auth.LoginAsync(user, pass);
                string srvMsg = auth.response.message; if (string.IsNullOrEmpty(srvMsg) && data != null && data.TryGetValue("message", out var m) && m != null) srvMsg = m.ToString();
                if (string.IsNullOrEmpty(srvMsg)) srvMsg = "Login successful";
                SetStatus($"{srvMsg} — user {user} (session {auth.SessionToken?.Substring(0, Math.Min(12, auth.SessionToken.Length))}...)", isOk: true);
                UpdateDashboard(); tabAuth.SelectedTab = tabDashboard;
            }
            catch (EllenAuthException ex) { SetStatus($"login failed: {auth?.response?.message ?? ex.Message}", isError: true); }
            catch (Exception ex) { SetStatus($"login error: {ex.Message}", isError: true); }
            finally { busy = false; btnLogin.Enabled = true; }
        }

        private async void btnRegister_Click(object sender, EventArgs e)
        {
            if (busy) return;
            string user = txtUsernameReg.Text.Trim(); string pass = txtPasswordReg.Text; string key = txtKeyReg.Text.Trim();
            if (string.IsNullOrWhiteSpace(user) || user.Length < 3) { SetStatus("Enter username (3-32 chars).", isError: true); return; }
            if (string.IsNullOrWhiteSpace(pass) || pass.Length < 4) { SetStatus("Enter password (4-64 chars).", isError: true); return; }
            if (string.IsNullOrWhiteSpace(key) || !key.StartsWith("RAFF-")) { SetStatus("Enter valid license key (RAFF-XXXX...).", isError: true); return; }
            if (auth == null) auth = new EllenAuth.EllenAuth(APP_NAME, OWNER_ID, APP_SECRET, APP_VERSION, API_URL);
            if (!auth.Initialized) { SetStatus("Re-init...", isError: false); try { await auth.InitAsync(); } catch (Exception ex) { SetStatus($"init failed: {ex.Message}", isError: true); return; } }
            busy = true; btnRegister.Enabled = false; SetStatus($"register {user} with key {key.Substring(0, Math.Min(12, key.Length))}...");
            try
            {
                var regData = await auth.RegisterAsync(user, pass, key);
                string regMsg = auth.response.message; if (string.IsNullOrEmpty(regMsg) && regData != null && regData.TryGetValue("message", out var rm) && rm != null) regMsg = rm.ToString();
                if (string.IsNullOrEmpty(regMsg)) regMsg = "Registered";
                SetStatus($"{regMsg} — now logging in {user} ...");
                try
                {
                    var loginData = await auth.LoginAsync(user, pass);
                    string loginMsg = auth.response.message; if (string.IsNullOrEmpty(loginMsg) && loginData != null && loginData.TryGetValue("message", out var lm) && lm != null) loginMsg = lm.ToString();
                    if (string.IsNullOrEmpty(loginMsg)) loginMsg = "Login successful";
                    SetStatus($"{loginMsg} — welcome {user} (session {auth.SessionToken?.Substring(0, Math.Min(12, auth.SessionToken.Length))}...)", isOk: true);
                    tabAuth.SelectedTab = tabDashboard; txtUsernameLogin.Text = user; txtPasswordLogin.Text = pass; UpdateDashboard();
                }
                catch (EllenAuthException lex) { SetStatus($"registered but auto-login failed: {auth?.response?.message ?? lex.Message}", isError: true); }
            }
            catch (EllenAuthException ex)
            {
                string detail = auth?.response?.message ?? ex.Message;
                bool isTimeout = detail.ToLower().Contains("timeout") || detail.ToLower().Contains("canceled") || detail.ToLower().Contains("cancelled");
                if (isTimeout)
                {
                    SetStatus($"register timeout — trying login...", isError: false);
                    try { var loginData = await auth.LoginAsync(user, pass); string loginMsg = auth.response.message; if (string.IsNullOrEmpty(loginMsg) && loginData != null && loginData.TryGetValue("message", out var lm2) && lm2 != null) loginMsg = lm2.ToString(); SetStatus($"{loginMsg} — welcome {user} (recovered)", isOk: true); tabAuth.SelectedTab = tabDashboard; UpdateDashboard(); return; }
                    catch (Exception lex2) { SetStatus($"register timeout: {detail} — login fallback failed: {(lex2 as EllenAuthException)?.Message ?? lex2.Message}", isError: true); return; }
                }
                SetStatus($"register failed: {detail}", isError: true);
            }
            catch (Exception ex)
            {
                string msg = ex.Message; bool isTimeout = msg.ToLower().Contains("canceled") || msg.ToLower().Contains("timeout");
                if (isTimeout) { SetStatus("register timeout — trying login fallback...", isError: false); try { var loginData = await auth.LoginAsync(user, pass); string loginMsg = auth.response.message; if (string.IsNullOrEmpty(loginMsg) && loginData != null && loginData.TryGetValue("message", out var lm3) && lm3 != null) loginMsg = lm3.ToString(); SetStatus($"{loginMsg} — welcome {user}", isOk: true); return; } catch { } }
                SetStatus($"register error: {msg}", isError: true);
            }
            finally { busy = false; btnRegister.Enabled = true; }
        }

        private async void btnLicenseOnly_Click(object sender, EventArgs e)
        {
            if (busy) return;
            string key = txtLicenseOnly.Text.Trim();
            if (string.IsNullOrWhiteSpace(key) || !key.StartsWith("RAFF-")) { SetStatus("Enter valid RAFF- key for license-only auth.", isError: true); return; }
            if (auth == null) auth = new EllenAuth.EllenAuth(APP_NAME, OWNER_ID, APP_SECRET, APP_VERSION, API_URL);
            if (!auth.Initialized) { try { await auth.InitAsync(); } catch (Exception ex) { SetStatus($"init failed: {ex.Message}", isError: true); return; } }
            busy = true; btnLicenseOnly.Enabled = false; SetStatus($"license {key.Substring(0, Math.Min(12, key.Length))}...");
            try
            {
                var data = await auth.LicenseAsync(key);
                string msg = auth.response.message; if (string.IsNullOrEmpty(msg) && data != null && data.TryGetValue("message", out var m) && m != null) msg = m.ToString();
                if (string.IsNullOrEmpty(msg)) msg = "License validated";
                SetStatus($"{msg} — level {(auth.user_data?.subscriptions?.Count >0 ? auth.user_data.subscriptions[0].subscription : "?")} (session {auth.SessionToken?.Substring(0, Math.Min(12, auth.SessionToken.Length))}...)", isOk: true);
                UpdateDashboard(); tabAuth.SelectedTab = tabDashboard;
            }
            catch (EllenAuthException ex) { SetStatus($"license failed: {auth?.response?.message ?? ex.Message}", isError: true); }
            catch (Exception ex) { SetStatus($"license error: {ex.Message}", isError: true); }
            finally { busy = false; btnLicenseOnly.Enabled = true; }
        }

        private async void btnLogOut_Click(object sender, EventArgs e)
        {
            if (auth == null || string.IsNullOrEmpty(auth.SessionToken)) { SetStatus("Not logged in.", isError: true); return; }
            try { await auth.logoutAsync(); SetStatus("Logged out — session invalidated.", isOk: true); UpdateDashboard(); } catch (EllenAuthException ex) { SetStatus($"logout failed: {ex.Message}", isError: true); } catch (Exception ex) { SetStatus($"logout error: {ex.Message}", isError: true); }
        }

        private async void btnChangeUser_Click(object sender, EventArgs e)
        {
            if (auth == null || string.IsNullOrEmpty(auth.SessionToken)) { SetStatus("Login first to change username.", isError: true); return; }
            string newUser = PromptForInput("Enter new username (3-32 chars):", "Change Username", auth.user_data?.username ?? "");
            if (string.IsNullOrWhiteSpace(newUser)) return;
            try { await auth.changeUsernameAsync(newUser); SetStatus($"Username changed to {newUser}", isOk: true); UpdateDashboard(); } catch (EllenAuthException ex) { SetStatus($"changeUsername failed: {ex.Message}", isError: true); } catch (Exception ex) { SetStatus($"changeUsername error: {ex.Message}", isError: true); }
        }

        private string PromptForInput(string prompt, string title, string defaultVal)
        {
            Form p = new Form() { Width = 380, Height = 150, FormBorderStyle = FormBorderStyle.FixedDialog, Text = title, StartPosition = FormStartPosition.CenterParent, MinimizeBox = false, MaximizeBox = false };
            Label l = new Label() { Left = 14, Top = 14, Width = 340, Text = prompt, AutoSize = false };
            TextBox t = new TextBox() { Left = 14, Top = 36, Width = 340, Text = defaultVal };
            Button ok = new Button() { Text = "OK", Left = 188, Top = 72, Width = 80, DialogResult = DialogResult.OK };
            Button cancel = new Button() { Text = "Cancel", Left = 274, Top = 72, Width = 80, DialogResult = DialogResult.Cancel };
            p.Controls.Add(l); p.Controls.Add(t); p.Controls.Add(ok); p.Controls.Add(cancel);
            p.AcceptButton = ok; p.CancelButton = cancel;
            return p.ShowDialog() == DialogResult.OK ? t.Text.Trim() : null;
        }

        private async void btnSelfBan_Click(object sender, EventArgs e)
        {
            if (auth == null || string.IsNullOrEmpty(auth.SessionToken)) { SetStatus("Login first to self-ban.", isError: true); return; }
            var res = MessageBox.Show("Self-ban this HWID/IP? This will block future logins.", "Confirm Ban", MessageBoxButtons.YesNo, MessageBoxIcon.Warning);
            if (res != DialogResult.Yes) return;
            try { await auth.banAsync("self-ban via WinForms"); SetStatus("Self-ban executed — HWID blacklisted.", isOk: true); } catch (EllenAuthException ex) { SetStatus($"ban failed: {ex.Message}", isError: true); } catch (Exception ex) { SetStatus($"ban error: {ex.Message}", isError: true); }
        }

        private async void btnFetchOnline_Click(object sender, EventArgs e)
        {
            if (auth == null) { SetStatus("Init first.", isError: true); return; }
            try
            {
                var users = await auth.fetchOnlineAsync();
                string msg = $"Online: {users.Count} users";
                if (users.Count > 0) msg += " — " + string.Join(", ", users.ConvertAll(u => u.credential ?? u.hwid));
                SetStatus(msg, isOk: true);
                UpdateDashboard();
            }
            catch (EllenAuthException ex) { SetStatus($"fetchOnline failed: {ex.Message}", isError: true); } catch (Exception ex) { SetStatus($"fetchOnline error: {ex.Message}", isError: true); }
        }

        // Vars & Files
        private async void btnGetVar_Click(object sender, EventArgs e)
        {
            if (auth == null) auth = new EllenAuth.EllenAuth(APP_NAME, OWNER_ID, APP_SECRET, APP_VERSION, API_URL);
            string varId = txtVarId.Text.Trim(); if (string.IsNullOrWhiteSpace(varId)) { lblVarResult.Text = "Result: enter var_id"; return; }
            try { string val = await auth.varAsync(varId); lblVarResult.Text = $"Result: {val}"; SetStatus($"var {varId} fetched", isOk: true); }
            catch (EllenAuthException ex) { lblVarResult.Text = $"Result: {ex.Message}"; SetStatus($"var failed: {ex.Message}", isError: true); }
            catch (Exception ex) { lblVarResult.Text = $"Result: {ex.Message}"; SetStatus($"var error: {ex.Message}", isError: true); }
        }

        private async void btnSetUserVar_Click(object sender, EventArgs e)
        {
            if (auth == null || string.IsNullOrEmpty(auth.SessionToken)) { SetStatus("Login first to set user var.", isError: true); return; }
            string k = txtUserVarKey.Text.Trim(); string v = txtUserVarValue.Text;
            if (string.IsNullOrWhiteSpace(k)) { SetStatus("Enter user var key.", isError: true); return; }
            try { bool ok = await auth.setvar(k, v); if (ok) SetStatus($"setvar {k} OK", isOk: true); } catch (EllenAuthException ex) { SetStatus($"setvar failed: {ex.Message}", isError: true); } catch (Exception ex) { SetStatus($"setvar error: {ex.Message}", isError: true); }
        }

        private async void btnGetUserVar_Click(object sender, EventArgs e)
        {
            if (auth == null || string.IsNullOrEmpty(auth.SessionToken)) { SetStatus("Login first to get user var.", isError: true); return; }
            string k = txtUserVarKey.Text.Trim(); if (string.IsNullOrWhiteSpace(k)) { SetStatus("Enter var key to get.", isError: true); return; }
            try { string val = await auth.getvar(k); txtUserVarValue.Text = val; SetStatus($"getvar {k} = {val}", isOk: true); } catch (EllenAuthException ex) { SetStatus($"getvar failed: {ex.Message}", isError: true); } catch (Exception ex) { SetStatus($"getvar error: {ex.Message}", isError: true); }
        }

        private async void btnDownloadFile_Click(object sender, EventArgs e)
        {
            if (auth == null || string.IsNullOrEmpty(auth.SessionToken)) { SetStatus("Login first to download.", isError: true); return; }
            string fid = txtFileId.Text.Trim(); if (string.IsNullOrWhiteSpace(fid)) { SetStatus("Enter file ID.", isError: true); return; }
            try
            {
                byte[] data = await auth.downloadAsync(fid);
                string path = Path.Combine(Path.GetTempPath(), fid + ".bin");
                bool hasSaveDlg = false;
                try
                {
                    using (var dlg = new SaveFileDialog() { FileName = fid + ".bin", Filter = "All files (*.*)|*.*", InitialDirectory = Environment.GetFolderPath(Environment.SpecialFolder.Desktop) })
                    {
                        if (dlg.ShowDialog() == DialogResult.OK) { File.WriteAllBytes(dlg.FileName, data); SetStatus($"Downloaded {data.Length} bytes to {dlg.FileName}", isOk: true); hasSaveDlg = true; }
                    }
                } catch { }
                if (!hasSaveDlg) { File.WriteAllBytes(path, data); SetStatus($"Downloaded {data.Length} bytes to temp: {path}", isOk: true); }
            }
            catch (EllenAuthException ex) { SetStatus($"download failed: {ex.Message}", isError: true); } catch (Exception ex) { SetStatus($"download error: {ex.Message}", isError: true); }
        }

        private async void btnWebhookTest_Click(object sender, EventArgs e)
        {
            if (auth == null || string.IsNullOrEmpty(auth.SessionToken)) { SetStatus("Login first for webhook.", isError: true); return; }
            try
            {
                string resp = await auth.webhookAsync("test", "", "hello from WinForms", "text/plain");
                SetStatus($"webhook response: {(resp ?? "").Substring(0, Math.Min(80, (resp ?? "").Length))}", isOk: true);
            }
            catch (EllenAuthException ex) { SetStatus($"webhook failed: {ex.Message}", isError: true); } catch (Exception ex) { SetStatus($"webhook error: {ex.Message}", isError: true); }
        }

        // Chat
        private async void btnChatSend_Click(object sender, EventArgs e)
        {
            if (auth == null || string.IsNullOrEmpty(auth.SessionToken)) { SetStatus("Login first to chat.", isError: true); return; }
            string channel = txtChannel.Text.Trim(); if (string.IsNullOrWhiteSpace(channel)) channel = "general";
            string msg = txtChatInput.Text.Trim(); if (string.IsNullOrWhiteSpace(msg)) { SetStatus("Enter message.", isError: true); return; }
            try { bool ok = await auth.chatsendAsync(msg, channel); if (ok) { txtChatInput.Text = ""; SetStatus($"chat sent to #{channel}", isOk: true); await RefreshChat(); } }
            catch (EllenAuthException ex) { SetStatus($"chatsend failed: {ex.Message}", isError: true); } catch (Exception ex) { SetStatus($"chatsend error: {ex.Message}", isError: true); }
        }

        private async void btnChatRefresh_Click(object sender, EventArgs e) { await RefreshChat(); }

        private async Task RefreshChat()
        {
            if (auth == null || string.IsNullOrEmpty(auth.SessionToken)) { SetStatus("Login first to fetch chat.", isError: true); return; }
            string channel = txtChannel.Text.Trim(); if (string.IsNullOrWhiteSpace(channel)) channel = "general";
            try
            {
                var msgs = await auth.chatgetAsync(channel);
                lstChatLog.Items.Clear();
                foreach (var m in msgs) lstChatLog.Items.Add($"[{m.timestamp ?? ""}] {m.sender}: {m.message}");
                if (msgs.Count > 0) lstChatLog.TopIndex = lstChatLog.Items.Count - 1;
                SetStatus($"chat #{channel}: {msgs.Count} messages", isOk: true);
            }
            catch (EllenAuthException ex) { SetStatus($"chatget failed: {ex.Message}", isError: true); } catch (Exception ex) { SetStatus($"chatget error: {ex.Message}", isError: true); }
        }

        // ---------- Advanced tab handlers — full SDK coverage (live 2026) ----------
        private async void btnFetchStats_Click(object sender, EventArgs e)
        {
            if (auth == null) { SetStatus("Init first.", isError: true); return; }
            try { await auth.fetchStats(); string s = $"Stats: users {auth.app_data.numUsers} online {auth.app_data.numOnlineUsers} keys {auth.app_data.numKeys} ver {auth.app_data.version}"; SetStatus(s, isOk: true); UpdateDashboard(); lblVarResult.Text = "Result: " + s; }
            catch (EllenAuthException ex) { SetStatus($"fetchStats failed: {ex.Message}", isError: true); } catch (Exception ex) { SetStatus($"fetchStats error: {ex.Message}", isError: true); }
        }
        private async void btnValidate_Click(object sender, EventArgs e)
        {
            if (auth == null || string.IsNullOrEmpty(auth.SessionToken)) { SetStatus("Login/license first — no session.", isError: true); return; }
            try { bool ok = await auth.ValidateAsync(); SetStatus(ok ? $"Session valid — hwid {auth.user_data?.hwid ?? EllenAuth.EllenAuth.GetHWID()}" : $"Session invalid: {auth.response.message}", isOk: ok, isError: !ok); }
            catch (Exception ex) { SetStatus($"validate error: {ex.Message}", isError: true); }
        }
        private void btnCheckBlack_Click(object sender, EventArgs e)
        {
            if (auth == null) { SetStatus("Init first.", isError: true); return; }
            try { bool black = auth.checkblack(); SetStatus(black ? "Blacklisted (HWID/IP blocked)" : "Not blacklisted — clean", isError: black, isOk: !black); }
            catch (EllenAuthException ex) { SetStatus($"checkblack failed: {ex.Message}", isError: true); } catch (Exception ex) { SetStatus($"checkblack error: {ex.Message}", isError: true); }
        }
        private void btnExpiryDemo_Click(object sender, EventArgs e)
        {
            if (auth == null) { SetStatus("Login first to see expiry.", isError: true); return; }
            try
            {
                string d = auth.expirydaysleft("days"), h = auth.expirydaysleft("hours"), m = auth.expirydaysleft("months");
                string sub = auth.user_data?.subscriptions?.Count > 0 ? (auth.user_data.subscriptions[0].subscription ?? "default") : "—";
                SetStatus($"Expiry: {d} days / {h} hours / {m} months — sub {sub}", isOk: true);
            } catch (Exception ex) { SetStatus($"expirydaysleft error: {ex.Message}", isError: true); }
        }
        private async void btnUpgrade_Click(object sender, EventArgs e)
        {
            string user = txtUpgradeUser.Text.Trim(); string key = txtUpgradeKey.Text.Trim();
            if (string.IsNullOrWhiteSpace(user) || string.IsNullOrWhiteSpace(key)) { SetStatus("Enter username + RAFF-key to upgrade.", isError: true); return; }
            if (auth == null) auth = new EllenAuth.EllenAuth(APP_NAME, OWNER_ID, APP_SECRET, APP_VERSION, API_URL);
            try { await auth.upgradeAsync(user, key); SetStatus($"Upgrade OK — {user} → license {key.Substring(0, Math.Min(12, key.Length))}...", isOk: true); } catch (EllenAuthException ex) { SetStatus($"upgrade failed: {ex.Message}", isError: true); } catch (Exception ex) { SetStatus($"upgrade error: {ex.Message}", isError: true); }
        }
        private async void btnForgot_Click(object sender, EventArgs e)
        {
            string user = txtForgotUser.Text.Trim(); string email = txtForgotEmail.Text.Trim();
            if (string.IsNullOrWhiteSpace(user) || string.IsNullOrWhiteSpace(email)) { SetStatus("Enter username + email for forgot.", isError: true); return; }
            if (auth == null) auth = new EllenAuth.EllenAuth(APP_NAME, OWNER_ID, APP_SECRET, APP_VERSION, API_URL);
            if (!auth.Initialized) try { await auth.InitAsync(); } catch (Exception ex) { SetStatus($"init failed: {ex.Message}", isError: true); return; }
            try { await auth.forgotAsync(user, email); SetStatus($"Forgot sent — check seller dashboard for {user}", isOk: true); } catch (EllenAuthException ex) { SetStatus($"forgot failed: {ex.Message}", isError: true); } catch (Exception ex) { SetStatus($"forgot error: {ex.Message}", isError: true); }
        }
        private async void btnLog_Click(object sender, EventArgs e)
        {
            if (auth == null || string.IsNullOrEmpty(auth.SessionToken)) { SetStatus("Login first to send log (needs session).", isError: true); return; }
            string msg = txtLogMsg.Text.Trim(); if (string.IsNullOrWhiteSpace(msg)) { SetStatus("Enter log message.", isError: true); return; }
            try { await auth.logAsync(msg); SetStatus($"Log sent: {msg}", isOk: true); } catch (Exception ex) { SetStatus($"log error: {ex.Message}", isError: true); }
        }
    }
}
