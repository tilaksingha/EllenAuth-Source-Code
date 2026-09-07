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
        // ELLEN AUTH — HARDCODED CONFIG (Simple example)
        // Copy these 5 values from Discord /details for your app.
        // No UI fields — declared statically here as requested.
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
            // show HWID immediately (SID per spec)
            try
            {
                string hwid = EllenAuth.EllenAuth.GetHWID();
                txtHwid.Text = hwid;
            }
            catch (Exception ex)
            {
                txtHwid.Text = "error: " + ex.Message;
            }

            // Disable login until init finishes
            btnLogin.Enabled = false;
            lblStatus.ForeColor = Color.Gray;
            lblStatus.Text = $"Status: init {APP_NAME} v{APP_VERSION} ...";

            // Auth init on form load as requested
            auth = new EllenAuth.EllenAuth(APP_NAME, OWNER_ID, APP_SECRET, APP_VERSION, API_URL);
            try
            {
                bool ok = await auth.InitAsync();
                if (ok)
                {
                    lblStatus.ForeColor = Color.FromArgb(0, 128, 0);
                    lblStatus.Text = $"Status: init OK — enter RAFF-XXXX key and Login";
                    btnLogin.Enabled = true;
                    txtKey.Focus();
                    txtKey.SelectAll();
                }
            }
            catch (EllenAuthException ex)
            {
                lblStatus.ForeColor = Color.Red;
                lblStatus.Text = $"Init failed: {ex.Message}";
                MessageBox.Show(ex.Message, "ELLEN AUTH — Init failed", MessageBoxButtons.OK, MessageBoxIcon.Error);
                // keep btn disabled if init really failed (version mismatch / bad secret)
                // allow retry? enable with warning
                btnLogin.Enabled = true;
            }
            catch (Exception ex)
            {
                lblStatus.ForeColor = Color.Red;
                lblStatus.Text = $"Init error: {ex.Message}";
                MessageBox.Show(
                    $"{ex.Message}\n\nAPI: {API_URL}\nCheck API is running and APP_* constants in Form1.cs:12-18",
                    "ELLEN AUTH — Init error", MessageBoxButtons.OK, MessageBoxIcon.Error);
                btnLogin.Enabled = true;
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
                var r = MessageBox.Show(
                    $"Key should start with RAFF- (you entered {key.Substring(0, Math.Min(10, key.Length))}...)\nContinue anyway?",
                    "ELLEN AUTH", MessageBoxButtons.YesNo, MessageBoxIcon.Warning);
                if (r != DialogResult.Yes) return;
            }

            // Ensure init
            if (auth == null)
                auth = new EllenAuth.EllenAuth(APP_NAME, OWNER_ID, APP_SECRET, APP_VERSION, API_URL);

            if (!auth.Initialized)
            {
                lblStatus.ForeColor = Color.Gray;
                lblStatus.Text = "Status: re-init...";
                try
                {
                    await auth.InitAsync();
                }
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

                // License OK — also validate session
                bool valid = await auth.ValidateAsync();

                if (valid)
                {
                    lblStatus.ForeColor = Color.FromArgb(0, 128, 0);
                    lblStatus.Text = "✓ License valid — access granted";
                    MessageBox.Show(
                        $"✓ ELLEN AUTH — License Valid\n\nApp: {APP_NAME} v{APP_VERSION}\nKey: {key}\nHWID: {txtHwid.Text}\nSession: {auth.SessionToken?.Substring(0, Math.Min(12, auth.SessionToken.Length))}...\n\nYou can now run protected code.",
                        "ELLEN AUTH — Success", MessageBoxButtons.OK, MessageBoxIcon.Information);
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
                    MessageBox.Show($"{ex.Message}\n\nThis key has hwid_lock=true (per-key). Reset via Discord /key-reset-hwid or create key with hwid_lock False.",
                        "ELLEN AUTH — HWID", MessageBoxButtons.OK, MessageBoxIcon.Warning);
                else if (ex.Message.ToLower().Contains("expired") || ex.Message.ToLower().Contains("expiry"))
                    MessageBox.Show(ex.Message, "ELLEN AUTH — Expired", MessageBoxButtons.OK, MessageBoxIcon.Warning);
                else
                    MessageBox.Show(ex.Message, "ELLEN AUTH — Failed", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
            catch (Exception ex)
            {
                lblStatus.ForeColor = Color.Red;
                lblStatus.Text = $"Error: {ex.Message}";
                MessageBox.Show(ex.Message, "ELLEN AUTH — Error", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
            finally
            {
                btnLogin.Enabled = true;
            }
        }
    }
}
