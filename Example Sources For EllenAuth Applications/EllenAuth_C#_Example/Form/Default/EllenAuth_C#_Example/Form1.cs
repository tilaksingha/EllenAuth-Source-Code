using System;
using System.Drawing;
using System.Threading.Tasks;
using System.Windows.Forms;

namespace EllenAuth
{
    public partial class Form1 : Form
    {
        private EllenAuth auth;

        public Form1()
        {
            InitializeComponent();
        }

        private void Form1_Load(object sender, EventArgs e)
        {
            try
            {
                string hwid = EllenAuth.GetHWID();
                txtHwid.Text = hwid;
                Log($"[HWID] {hwid} (WindowsIdentity SID, per-key hwid_lock)");
                Log($"[ELLEN AUTH] Project Raff v2.3 — subs default/vip + users (username/password) + per-key hwid_lock");
            }
            catch (Exception ex)
            {
                Log($"[ERR] HWID: {ex.Message}");
            }
        }

        private EllenAuth BuildAuth()
        {
            string name = txtAppName.Text.Trim();
            string ownerid = txtOwnerId.Text.Trim();
            string secret = txtSecret.Text.Trim();
            string version = txtVersion.Text.Trim();
            string apiUrl = txtApiUrl.Text.Trim();

            if (name.Length < 2) throw new Exception("app name required (from /details app list)");
            if (ownerid.Length != 10) throw new Exception("client id (ownerid) must be 10 chars (from /details)");
            if (secret.Length != 64) throw new Exception("secret must be 64 hex (from /details) — example b288db52ddd35b58ff66ecdcb234166273c6060fd7b55fb2aab0124147a9347b");
            if (string.IsNullOrWhiteSpace(version)) throw new Exception("version required");

            return new EllenAuth(name, ownerid, secret, version, apiUrl);
        }

        private void Log(string msg)
        {
            string line = $"[{DateTime.Now:HH:mm:ss}] {msg}";
            if (txtLog.InvokeRequired)
                txtLog.Invoke(new Action(() => { txtLog.AppendText(line + Environment.NewLine); }));
            else
            {
                txtLog.AppendText(line + Environment.NewLine);
                txtLog.SelectionStart = txtLog.Text.Length;
                txtLog.ScrollToCaret();
            }
        }

        private void SetStatus(string msg, Color col)
        {
            if (lblStatus.InvokeRequired)
                lblStatus.Invoke(new Action(() => { lblStatus.Text = msg; lblStatus.ForeColor = col; }));
            else
            {
                lblStatus.Text = msg;
                lblStatus.ForeColor = col;
            }
        }

        private async void btnInit_Click(object sender, EventArgs e)
        {
            try
            {
                btnInit.Enabled = false;
                SetStatus("Initing...", Color.Gray);
                Log($"[INIT] {txtAppName.Text} v{txtVersion.Text} ownerid {txtOwnerId.Text.Substring(0,4)}...");

                auth = BuildAuth();
                bool ok = await auth.InitAsync();
                if (ok)
                {
                    SetStatus("Init OK — now Go with RAFF-XXXX or Register/Login user", Color.FromArgb(0, 128, 0));
                    Log("[OK] Init OK — server version matches");
                }
            }
            catch (EllenAuthException ex)
            {
                SetStatus($"Init failed: {ex.Message}", Color.Red);
                Log($"[ERR] {ex.Message}");
                MessageBox.Show(ex.Message, "ELLEN AUTH — Init failed", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
            catch (Exception ex)
            {
                SetStatus($"Init error: {ex.Message}", Color.Red);
                Log($"[ERR] {ex.Message}");
            }
            finally { btnInit.Enabled = true; }
        }

        private async void btnLogin_Click(object sender, EventArgs e)
        {
            string key = txtLicense.Text.Trim();
            if (string.IsNullOrWhiteSpace(key) || !key.StartsWith("RAFF-"))
            {
                MessageBox.Show("Enter full RAFF-XXXX-XXXX-XXXX-XXXX key (from /key-create, copy full)", "ELLEN AUTH", MessageBoxButtons.OK, MessageBoxIcon.Warning);
                return;
            }

            try
            {
                btnLogin.Enabled = false;
                SetStatus($"Authing {key.Substring(0,10)}...", Color.Gray);
                Log($"[LICENSE] key {key.Substring(0,10)}... hwid {txtHwid.Text.Substring(0,12)}...");

                if (auth == null)
                {
                    Log("[INFO] Auto Init...");
                    auth = BuildAuth();
                    await auth.InitAsync();
                }

                var doc = await auth.LicenseAsync(key);
                string msg = doc.RootElement.GetProperty("message").GetString();
                var info = doc.RootElement.GetProperty("info");
                int lvl = info.TryGetProperty("level", out var lv) ? lv.GetInt32() : 1;
                string sub = info.TryGetProperty("subscription", out var s) ? s.GetString() : "default";
                Log($"[OK] {msg} — level {lvl} sub {sub}");

                bool valid = await auth.ValidateAsync();
                if (valid)
                {
                    SetStatus($"✓ License valid — sub {sub} lvl {lvl} (per-key hwid_lock)", Color.FromArgb(0, 128, 0));
                    Log("[OK] Validate OK — session valid");
                    MessageBox.Show(
                        $"✓ ELLEN AUTH — License Valid\n\nKey: {key}\nHWID: {txtHwid.Text}\nSession: {auth.SessionToken?.Substring(0,12)}...\nSub: {sub} Level {lvl}\n\nThis Windows Forms app can now run protected code.",
                        "ELLEN AUTH — Success", MessageBoxButtons.OK, MessageBoxIcon.Information);
                }
                else
                {
                    SetStatus("License ok but session invalid", Color.OrangeRed);
                }
            }
            catch (EllenAuthException ex)
            {
                SetStatus($"Failed: {ex.Message}", Color.Red);
                Log($"[FAIL] {ex.Message}");
                if (ex.Message.ToLower().Contains("hwid"))
                    MessageBox.Show($"{ex.Message}\n\nThis key has hwid_lock=true (per-key). Use /key-reset-hwid or create key with hwid_lock False.", "ELLEN AUTH — HWID", MessageBoxButtons.OK, MessageBoxIcon.Warning);
                else
                    MessageBox.Show(ex.Message, "ELLEN AUTH — Failed", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
            catch (Exception ex)
            {
                SetStatus($"Error: {ex.Message}", Color.Red);
                Log($"[ERR] {ex.Message}");
                MessageBox.Show(ex.Message, "ELLEN AUTH — Error", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
            finally { btnLogin.Enabled = true; }
        }

        private async void btnRegister_Click(object sender, EventArgs e)
        {
            string username = txtUsername.Text.Trim();
            string password = txtPassword.Text;
            string key = txtLicense.Text.Trim();
            string sub = txtSubscription.Text.Trim();
            if (string.IsNullOrWhiteSpace(sub)) sub = "default";
            if (username.Length < 3) { MessageBox.Show("Enter username 3-32", "ELLEN AUTH", MessageBoxButtons.OK, MessageBoxIcon.Warning); return; }
            if (password.Length < 4) { MessageBox.Show("Enter password 4-64", "ELLEN AUTH", MessageBoxButtons.OK, MessageBoxIcon.Warning); return; }
            if (string.IsNullOrWhiteSpace(key) || !key.StartsWith("RAFF-")) { MessageBox.Show("Enter RAFF-XXXX key from /key-create to register (3 fields username/password/key)", "ELLEN AUTH", MessageBoxButtons.OK, MessageBoxIcon.Warning); return; }
            try
            {
                btnRegister.Enabled = false;
                SetStatus($"Registering {username} with key {key.Substring(0,8)}... sub {sub}", Color.Gray);
                Log($"[REGISTER] user {username} key {key.Substring(0,8)}... sub {sub} hwid {txtHwid.Text.Substring(0,12)}...");
                if (auth == null) { auth = BuildAuth(); await auth.InitAsync(); }
                var doc = await auth.RegisterAsync(username, password, key, null, sub == "default" ? null : sub);
                SetStatus($"✓ Registered {username} — sub {sub}", Color.FromArgb(0, 128, 0));
                Log($"[OK] Registered {username} sub {sub}");
                MessageBox.Show($"✓ Registered\n\nUser: {username}\nKey: {key}\nSub: {sub}\nHWID: {txtHwid.Text}\nSession: {auth.SessionToken?.Substring(0,12)}...", "ELLEN AUTH — Registered", MessageBoxButtons.OK, MessageBoxIcon.Information);
            }
            catch (EllenAuthException ex)
            {
                SetStatus($"Register failed: {ex.Message}", Color.Red);
                Log($"[FAIL] {ex.Message}");
                MessageBox.Show(ex.Message, "ELLEN AUTH — Register Failed", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
            catch (Exception ex)
            {
                SetStatus($"Error: {ex.Message}", Color.Red);
                Log($"[ERR] {ex.Message}");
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
                MessageBox.Show("Enter username & password", "ELLEN AUTH", MessageBoxButtons.OK, MessageBoxIcon.Warning); return;
            }
            try
            {
                btnUserLogin.Enabled = false;
                SetStatus($"Login {username} ...", Color.Gray);
                Log($"[LOGIN] user {username} hwid {txtHwid.Text.Substring(0,12)}...");
                if (auth == null) { auth = BuildAuth(); await auth.InitAsync(); }
                var doc = await auth.LoginAsync(username, password);
                var info = doc.RootElement.TryGetProperty("info", out var inf) ? inf : doc.RootElement;
                string sub = info.TryGetProperty("subscription", out var s) ? s.GetString() : "default";
                int lvl = info.TryGetProperty("level", out var lv) ? lv.GetInt32() : 1;
                SetStatus($"✓ User login OK — {username} sub {sub} lvl {lvl}", Color.FromArgb(0, 128, 0));
                Log($"[OK] Login {username} sub {sub}");
                MessageBox.Show($"✓ User Login Success\n\nUser: {username}\nSub: {sub} Level {lvl}\nHWID: {txtHwid.Text}\nSession: {auth.SessionToken?.Substring(0,12)}...", "ELLEN AUTH — User Login", MessageBoxButtons.OK, MessageBoxIcon.Information);
            }
            catch (EllenAuthException ex)
            {
                SetStatus($"Login failed: {ex.Message}", Color.Red);
                Log($"[FAIL] {ex.Message}");
                MessageBox.Show(ex.Message, "ELLEN AUTH — Login Failed", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
            catch (Exception ex)
            {
                SetStatus($"Error: {ex.Message}", Color.Red);
                Log($"[ERR] {ex.Message}");
                MessageBox.Show(ex.Message, "ELLEN AUTH — Error", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
            finally { btnUserLogin.Enabled = true; }
        }

        private void linkInvite_Click(object sender, EventArgs e)
        {
            try { System.Diagnostics.Process.Start("https://discord.com/oauth2/authorize?client_id=1545410426588897401&scope=bot+applications.commands&permissions=8"); } catch { }
            try { System.Diagnostics.Process.Start("https://github.com/tilaksingha/RAFF_AUTH"); } catch { }
        }
    }
}
