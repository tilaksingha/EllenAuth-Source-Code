using System;
using System.Drawing;
using System.Threading.Tasks;
using System.Windows.Forms;
using EllenAuth;

namespace EllenAuth_Examples_C__Forms_Simple
{
    public partial class Form1 : Form
    {
        // ============================================================
        // ELLEN AUTH — HARDCODED CONFIG (Simple example) — updated for subs/users
        // Copy these 5 values from Discord /details for your app.
        // No UI fields — declared statically here as requested.
        // Subscriptions: shared per ownerid, default 'default' level 1 auto.
        // ============================================================
        private const string APP_NAME = "raff2";
        private const string OWNER_ID = "TOUPPMTMC6"; // client id (ownerid) [10 chars static]
        private const string APP_SECRET = "501b3d87e2b03a5be7d44d80b6e5fdb46f4bd07f4bc3f1dbc35854019121757d"; // 64 hex
        private const string APP_VERSION = "2.5";
        private const string API_URL = "http://localhost:8000"; // change to production URL when deployed
        // ============================================================

        private EllenAuth.EllenAuth auth;

        public Form1()
        {
            InitializeComponent();
        }

        private async void Form1_Load(object sender, EventArgs e)
        {
            try
            {
                string hwid = EllenAuth.EllenAuth.GetHWID();
                txtHwid.Text = hwid;
            }
            catch (Exception ex)
            {
                txtHwid.Text = "error: " + ex.Message;
            }

            btnLogin.Enabled = false;
            btnRegister.Enabled = false;
            btnUserLogin.Enabled = false;
            lblStatus.ForeColor = Color.Gray;
            lblStatus.Text = $"Status: init {APP_NAME} v{APP_VERSION} (sub default) ...";

            auth = new EllenAuth.EllenAuth(APP_NAME, OWNER_ID, APP_SECRET, APP_VERSION, API_URL);
            try
            {
                bool ok = await auth.InitAsync();
                if (ok)
                {
                    lblStatus.ForeColor = Color.FromArgb(0, 128, 0);
                    lblStatus.Text = $"Status: init OK — enter RAFF-XXXX or register user (sub default lvl1)";
                    btnLogin.Enabled = true;
                    btnRegister.Enabled = true;
                    btnUserLogin.Enabled = true;
                    txtKey.Focus();
                    txtKey.SelectAll();
                }
            }
            catch (EllenAuthException ex)
            {
                lblStatus.ForeColor = Color.Red;
                lblStatus.Text = $"Init failed: {ex.Message}";
                MessageBox.Show(ex.Message, "ELLEN AUTH — Init failed", MessageBoxButtons.OK, MessageBoxIcon.Error);
                btnLogin.Enabled = true;
                btnRegister.Enabled = true;
                btnUserLogin.Enabled = true;
            }
            catch (Exception ex)
            {
                lblStatus.ForeColor = Color.Red;
                lblStatus.Text = $"Init error: {ex.Message}";
                MessageBox.Show($"{ex.Message}\n\nAPI: {API_URL}\nCheck API is running and APP_* constants in Form1.cs:16-20", "ELLEN AUTH — Init error", MessageBoxButtons.OK, MessageBoxIcon.Error);
                btnLogin.Enabled = true;
                btnRegister.Enabled = true;
                btnUserLogin.Enabled = true;
            }
        }

        private async void btnLogin_Click(object sender, EventArgs e)
        {
            string key = txtKey.Text.Trim();
            if (string.IsNullOrWhiteSpace(key))
            {
                MessageBox.Show("Enter your license key (RAFF-XXXX-XXXX-XXXX-XXXX)", "ELLEN AUTH", MessageBoxButtons.OK, MessageBoxIcon.Warning);
                txtKey.Focus();
                return;
            }
            if (!key.StartsWith("RAFF-"))
            {
                var r = MessageBox.Show($"Key should start with RAFF- (you entered {key.Substring(0, Math.Min(10, key.Length))}...)\nContinue anyway?", "ELLEN AUTH", MessageBoxButtons.YesNo, MessageBoxIcon.Warning);
                if (r != DialogResult.Yes) return;
            }
            if (auth == null)
                auth = new EllenAuth.EllenAuth(APP_NAME, OWNER_ID, APP_SECRET, APP_VERSION, API_URL);
            if (!auth.Initialized)
            {
                lblStatus.ForeColor = Color.Gray;
                lblStatus.Text = "Status: re-init...";
                try { await auth.InitAsync(); }
                catch (Exception ex)
                {
                    lblStatus.ForeColor = Color.Red;
                    lblStatus.Text = $"Init failed: {ex.Message}";
                    MessageBox.Show(ex.Message, "ELLEN AUTH — Init failed", MessageBoxButtons.OK, MessageBoxIcon.Error);
                    return;
                }
            }
            try
            {
                btnLogin.Enabled = false;
                lblStatus.ForeColor = Color.Gray;
                lblStatus.Text = $"Status: checking {key.Substring(0, Math.Min(10, key.Length))}...";
                var data = await auth.LicenseAsync(key);
                bool valid = await auth.ValidateAsync();
                if (valid)
                {
                    lblStatus.ForeColor = Color.FromArgb(0, 128, 0);
                    lblStatus.Text = "✓ License valid — access granted (sub via key)";
                    var info = data.ContainsKey("info") ? data["info"] : null;
                    string subInfo = "";
                    if (data.TryGetValue("info", out var inf) && inf is System.Collections.Generic.Dictionary<string,object> d && d.TryGetValue("subscription", out var s)) subInfo = $" Sub {s}";
                    MessageBox.Show($"✓ ELLEN AUTH — License Valid\n\nApp: {APP_NAME} v{APP_VERSION}\nKey: {key}\nHWID: {txtHwid.Text}\nSession: {auth.SessionToken?.Substring(0, Math.Min(12, auth.SessionToken.Length))}...\nSub:{subInfo}\n\nYou can now run protected code.", "ELLEN AUTH — Success", MessageBoxButtons.OK, MessageBoxIcon.Information);
                }
                else
                {
                    lblStatus.ForeColor = Color.OrangeRed;
                    lblStatus.Text = "License ok but session invalid — retry";
                    MessageBox.Show("License accepted but session validation failed. Try again.", "ELLEN AUTH", MessageBoxButtons.OK, MessageBoxIcon.Warning);
                }
            }
            catch (EllenAuthException ex)
            {
                lblStatus.ForeColor = Color.Red;
                lblStatus.Text = $"Failed: {ex.Message}";
                if (ex.Message.ToLower().Contains("hwid"))
                    MessageBox.Show($"{ex.Message}\n\nThis key has hwid_lock=true (per-key). Reset via Discord /key-reset-hwid or create key with hwid_lock False.", "ELLEN AUTH — HWID", MessageBoxButtons.OK, MessageBoxIcon.Warning);
                else
                    MessageBox.Show(ex.Message, "ELLEN AUTH — Failed", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
            catch (Exception ex)
            {
                lblStatus.ForeColor = Color.Red;
                lblStatus.Text = $"Error: {ex.Message}";
                MessageBox.Show(ex.Message, "ELLEN AUTH — Error", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
            finally { btnLogin.Enabled = true; }
        }

        private async void btnRegister_Click(object sender, EventArgs e)
        {
            string username = txtUsername.Text.Trim();
            string password = txtPassword.Text;
            string key = txtKey.Text.Trim();
            string sub = txtSubscription.Text.Trim();
            if (string.IsNullOrWhiteSpace(sub)) sub = "default";
            if (string.IsNullOrWhiteSpace(username) || username.Length < 3)
            {
                MessageBox.Show("Enter username 3-32 alnum _ -", "ELLEN AUTH", MessageBoxButtons.OK, MessageBoxIcon.Warning); return;
            }
            if (string.IsNullOrWhiteSpace(password) || password.Length < 4)
            {
                MessageBox.Show("Enter password 4-64", "ELLEN AUTH", MessageBoxButtons.OK, MessageBoxIcon.Warning); return;
            }
            if (string.IsNullOrWhiteSpace(key) || !key.StartsWith("RAFF-"))
            {
                MessageBox.Show("Enter full RAFF-XXXX key to register with (3 fields: username/password/key)", "ELLEN AUTH", MessageBoxButtons.OK, MessageBoxIcon.Warning); return;
            }
            if (auth == null) auth = new EllenAuth.EllenAuth(APP_NAME, OWNER_ID, APP_SECRET, APP_VERSION, API_URL);
            if (!auth.Initialized)
            {
                try { await auth.InitAsync(); } catch (Exception ex) { MessageBox.Show($"Init failed: {ex.Message}", "ELLEN AUTH", MessageBoxButtons.OK, MessageBoxIcon.Error); return; }
            }
            try
            {
                btnRegister.Enabled = false;
                lblStatus.ForeColor = Color.Gray;
                lblStatus.Text = $"Status: registering {username} with key {key.Substring(0,8)}... sub {sub}";
                var doc = await auth.RegisterAsync(username, password, key, null, sub == "default" ? null : sub);
                lblStatus.ForeColor = Color.FromArgb(0, 128, 0);
                lblStatus.Text = $"✓ Registered {username} — sub {sub} — level via key";
                MessageBox.Show($"✓ Registered\n\nUser: {username}\nKey: {key}\nSub: {sub}\nHWID: {txtHwid.Text}\nSession: {auth.SessionToken?.Substring(0,12)}...\n\nThis key's H is now bound (hwid_lock true by default).", "ELLEN AUTH — Registered", MessageBoxButtons.OK, MessageBoxIcon.Information);
            }
            catch (EllenAuthException ex)
            {
                lblStatus.ForeColor = Color.Red;
                lblStatus.Text = $"Register failed: {ex.Message}";
                MessageBox.Show(ex.Message, "ELLEN AUTH — Register Failed", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
            catch (Exception ex)
            {
                lblStatus.ForeColor = Color.Red;
                lblStatus.Text = $"Error: {ex.Message}";
                MessageBox.Show(ex.Message, "ELLEN AUTH — Error", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
            finally { btnRegister.Enabled = true; }
        }

        private async void btnUserLogin_Click(object sender, EventArgs e)
        {
            string username = txtUsername.Text.Trim();
            string password = txtPassword.Text;
            if (string.IsNullOrWhiteSpace(username) || string.IsNullOrWhiteSpace(password))
            {
                MessageBox.Show("Enter username & password for user login", "ELLEN AUTH", MessageBoxButtons.OK, MessageBoxIcon.Warning); return;
            }
            if (auth == null) auth = new EllenAuth.EllenAuth(APP_NAME, OWNER_ID, APP_SECRET, APP_VERSION, API_URL);
            if (!auth.Initialized)
            {
                try { await auth.InitAsync(); } catch (Exception ex) { MessageBox.Show($"Init failed: {ex.Message}", "ELLEN AUTH", MessageBoxButtons.OK, MessageBoxIcon.Error); return; }
            }
            try
            {
                btnUserLogin.Enabled = false;
                lblStatus.ForeColor = Color.Gray;
                lblStatus.Text = $"Status: login {username} ...";
                var doc = await auth.LoginAsync(username, password);
                lblStatus.ForeColor = Color.FromArgb(0, 128, 0);
                lblStatus.Text = $"✓ User login OK — {username}";
                MessageBox.Show($"✓ User Login — Success\n\nUser: {username}\nHWID: {txtHwid.Text}\nSession: {auth.SessionToken?.Substring(0,12)}...", "ELLEN AUTH — User Login", MessageBoxButtons.OK, MessageBoxIcon.Information);
            }
            catch (EllenAuthException ex)
            {
                lblStatus.ForeColor = Color.Red;
                lblStatus.Text = $"Login failed: {ex.Message}";
                MessageBox.Show(ex.Message, "ELLEN AUTH — Login Failed", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
            catch (Exception ex)
            {
                lblStatus.ForeColor = Color.Red;
                lblStatus.Text = $"Error: {ex.Message}";
                MessageBox.Show(ex.Message, "ELLEN AUTH — Error", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
            finally { btnUserLogin.Enabled = true; }
        }
    }
}
