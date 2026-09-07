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
                Log($"[ELLEN AUTH] Project Raff v2.3 — copy 4 from /details: app name + client id/secret/version");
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
                    SetStatus("Init OK — now Go with RAFF-XXXX", Color.FromArgb(0, 128, 0));
                    Log("[OK] Init OK — server version matches");
                    // Also show in UI that init is done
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
                Log($"[OK] {msg} — level {doc.RootElement.GetProperty("info").GetProperty("level").GetInt32()}");

                bool valid = await auth.ValidateAsync();
                if (valid)
                {
                    SetStatus("✓ License valid — access granted (per-key hwid_lock respected)", Color.FromArgb(0, 128, 0));
                    Log("[OK] Validate OK — session valid");
                    // Example: fetch var
                    // string var = await auth.VarAsync("announcement");
                    // Log($"[VAR] {var}");

                    MessageBox.Show(
                        $"✓ ELLEN AUTH — License Valid\n\nKey: {key}\nHWID: {txtHwid.Text}\nSession: {auth.SessionToken?.Substring(0,12)}...\n\nThis Windows Forms app can now run protected code.",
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
                // Per-key hwid_lock handling: show if HWID mismatch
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

        private void linkInvite_Click(object sender, EventArgs e)
        {
            try { System.Diagnostics.Process.Start("https://discord.com/oauth2/authorize?client_id=1545410426588897401&scope=bot+applications.commands&permissions=8"); } catch { }
            try { System.Diagnostics.Process.Start("https://github.com/tilaksingha/RAFF_AUTH"); } catch { }
        }
    }
}
