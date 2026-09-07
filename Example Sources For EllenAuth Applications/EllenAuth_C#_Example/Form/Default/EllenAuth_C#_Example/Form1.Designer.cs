namespace EllenAuth
{
    partial class Form1
    {
        private System.ComponentModel.IContainer components = null;
        private System.Windows.Forms.Label lblTitle;
        private System.Windows.Forms.Label lblSub;
        private System.Windows.Forms.GroupBox gbConfig;
        private System.Windows.Forms.Label lblAppName;
        private System.Windows.Forms.TextBox txtAppName;
        private System.Windows.Forms.Label lblOwnerId;
        private System.Windows.Forms.TextBox txtOwnerId;
        private System.Windows.Forms.Label lblSecret;
        private System.Windows.Forms.TextBox txtSecret;
        private System.Windows.Forms.Label lblVersion;
        private System.Windows.Forms.TextBox txtVersion;
        private System.Windows.Forms.Label lblApiUrl;
        private System.Windows.Forms.TextBox txtApiUrl;
        private System.Windows.Forms.GroupBox gbAuth;
        private System.Windows.Forms.Label lblLicense;
        private System.Windows.Forms.TextBox txtLicense;
        private System.Windows.Forms.Button btnInit;
        private System.Windows.Forms.Button btnLogin;
        private System.Windows.Forms.Label lblHwid;
        private System.Windows.Forms.TextBox txtHwid;
        private System.Windows.Forms.Label lblStatus;
        private System.Windows.Forms.TextBox txtLog;
        private System.Windows.Forms.LinkLabel linkInvite;

        protected override void Dispose(bool disposing)
        {
            if (disposing && (components != null)) components.Dispose();
            base.Dispose(disposing);
        }

        private void InitializeComponent()
        {
            this.lblTitle = new System.Windows.Forms.Label();
            this.lblSub = new System.Windows.Forms.Label();
            this.gbConfig = new System.Windows.Forms.GroupBox();
            this.lblApiUrl = new System.Windows.Forms.Label();
            this.txtApiUrl = new System.Windows.Forms.TextBox();
            this.lblVersion = new System.Windows.Forms.Label();
            this.txtVersion = new System.Windows.Forms.TextBox();
            this.lblSecret = new System.Windows.Forms.Label();
            this.txtSecret = new System.Windows.Forms.TextBox();
            this.lblOwnerId = new System.Windows.Forms.Label();
            this.txtOwnerId = new System.Windows.Forms.TextBox();
            this.lblAppName = new System.Windows.Forms.Label();
            this.txtAppName = new System.Windows.Forms.TextBox();
            this.gbAuth = new System.Windows.Forms.GroupBox();
            this.lblHwid = new System.Windows.Forms.Label();
            this.txtHwid = new System.Windows.Forms.TextBox();
            this.lblLicense = new System.Windows.Forms.Label();
            this.txtLicense = new System.Windows.Forms.TextBox();
            this.btnInit = new System.Windows.Forms.Button();
            this.btnLogin = new System.Windows.Forms.Button();
            this.lblStatus = new System.Windows.Forms.Label();
            this.txtLog = new System.Windows.Forms.TextBox();
            this.linkInvite = new System.Windows.Forms.LinkLabel();
            this.gbConfig.SuspendLayout();
            this.gbAuth.SuspendLayout();
            this.SuspendLayout();
            // 
            // lblTitle
            // 
            this.lblTitle.AutoSize = true;
            this.lblTitle.Font = new System.Drawing.Font("Segoe UI", 16F, System.Drawing.FontStyle.Bold);
            this.lblTitle.ForeColor = System.Drawing.Color.FromArgb(((int)(((byte)(106)))), ((int)(((byte)(13)))), ((int)(((byte)(173)))));
            this.lblTitle.Location = new System.Drawing.Point(18, 14);
            this.lblTitle.Name = "lblTitle";
            this.lblTitle.Size = new System.Drawing.Size(177, 37);
            this.lblTitle.TabIndex = 0;
            this.lblTitle.Text = "ELLEN AUTH";
            // 
            // lblSub
            // 
            this.lblSub.AutoSize = true;
            this.lblSub.Font = new System.Drawing.Font("Segoe UI", 8F);
            this.lblSub.ForeColor = System.Drawing.Color.Gray;
            this.lblSub.Location = new System.Drawing.Point(20, 44);
            this.lblSub.Name = "lblSub";
            this.lblSub.Size = new System.Drawing.Size(496, 19);
            this.lblSub.TabIndex = 1;
            this.lblSub.Text = "Project Raff  •  WindowsIdentity HWID  •  Per-key hwid_lock  •  .NET Framework";
            // 
            // gbConfig
            // 
            this.gbConfig.Controls.Add(this.lblApiUrl);
            this.gbConfig.Controls.Add(this.txtApiUrl);
            this.gbConfig.Controls.Add(this.lblVersion);
            this.gbConfig.Controls.Add(this.txtVersion);
            this.gbConfig.Controls.Add(this.lblSecret);
            this.gbConfig.Controls.Add(this.txtSecret);
            this.gbConfig.Controls.Add(this.lblOwnerId);
            this.gbConfig.Controls.Add(this.txtOwnerId);
            this.gbConfig.Controls.Add(this.lblAppName);
            this.gbConfig.Controls.Add(this.txtAppName);
            this.gbConfig.Font = new System.Drawing.Font("Segoe UI", 8F, System.Drawing.FontStyle.Bold);
            this.gbConfig.Location = new System.Drawing.Point(20, 68);
            this.gbConfig.Name = "gbConfig";
            this.gbConfig.Size = new System.Drawing.Size(460, 158);
            this.gbConfig.TabIndex = 2;
            this.gbConfig.TabStop = false;
            this.gbConfig.Text = "①  Config — from /details (client id/secret/version + app name)";
            // 
            // lblApiUrl
            // 
            this.lblApiUrl.AutoSize = true;
            this.lblApiUrl.Font = new System.Drawing.Font("Segoe UI", 8F);
            this.lblApiUrl.Location = new System.Drawing.Point(14, 130);
            this.lblApiUrl.Name = "lblApiUrl";
            this.lblApiUrl.Size = new System.Drawing.Size(47, 19);
            this.lblApiUrl.TabIndex = 0;
            this.lblApiUrl.Text = "api url";
            // 
            // txtApiUrl
            // 
            this.txtApiUrl.Font = new System.Drawing.Font("Consolas", 7F);
            this.txtApiUrl.Location = new System.Drawing.Point(88, 128);
            this.txtApiUrl.Name = "txtApiUrl";
            this.txtApiUrl.Size = new System.Drawing.Size(360, 21);
            this.txtApiUrl.TabIndex = 1;
            this.txtApiUrl.Text = "http://localhost:8000";
            // 
            // lblVersion
            // 
            this.lblVersion.AutoSize = true;
            this.lblVersion.Font = new System.Drawing.Font("Segoe UI", 8F);
            this.lblVersion.Location = new System.Drawing.Point(14, 104);
            this.lblVersion.Name = "lblVersion";
            this.lblVersion.Size = new System.Drawing.Size(53, 19);
            this.lblVersion.TabIndex = 2;
            this.lblVersion.Text = "version";
            // 
            // txtVersion
            // 
            this.txtVersion.Font = new System.Drawing.Font("Consolas", 8F);
            this.txtVersion.Location = new System.Drawing.Point(88, 102);
            this.txtVersion.Name = "txtVersion";
            this.txtVersion.Size = new System.Drawing.Size(70, 23);
            this.txtVersion.TabIndex = 3;
            this.txtVersion.Text = "1.0";
            // 
            // lblSecret
            // 
            this.lblSecret.AutoSize = true;
            this.lblSecret.Font = new System.Drawing.Font("Segoe UI", 8F);
            this.lblSecret.Location = new System.Drawing.Point(14, 78);
            this.lblSecret.Name = "lblSecret";
            this.lblSecret.Size = new System.Drawing.Size(73, 19);
            this.lblSecret.TabIndex = 4;
            this.lblSecret.Text = "secret (64)";
            // 
            // txtSecret
            // 
            this.txtSecret.Font = new System.Drawing.Font("Consolas", 7F);
            this.txtSecret.Location = new System.Drawing.Point(88, 76);
            this.txtSecret.Name = "txtSecret";
            this.txtSecret.Size = new System.Drawing.Size(360, 21);
            this.txtSecret.TabIndex = 5;
            this.txtSecret.Text = "b288db52ddd35b58ff66ecdcb234166273c6060fd7b55fb2aab0124147a9347b";
            // 
            // lblOwnerId
            // 
            this.lblOwnerId.AutoSize = true;
            this.lblOwnerId.Font = new System.Drawing.Font("Segoe UI", 8F);
            this.lblOwnerId.Location = new System.Drawing.Point(14, 52);
            this.lblOwnerId.Name = "lblOwnerId";
            this.lblOwnerId.Size = new System.Drawing.Size(56, 19);
            this.lblOwnerId.TabIndex = 6;
            this.lblOwnerId.Text = "client id";
            // 
            // txtOwnerId
            // 
            this.txtOwnerId.Font = new System.Drawing.Font("Consolas", 8F);
            this.txtOwnerId.Location = new System.Drawing.Point(88, 50);
            this.txtOwnerId.Name = "txtOwnerId";
            this.txtOwnerId.Size = new System.Drawing.Size(158, 23);
            this.txtOwnerId.TabIndex = 7;
            this.txtOwnerId.Text = "AKTLUCQ0BE";
            // 
            // lblAppName
            // 
            this.lblAppName.AutoSize = true;
            this.lblAppName.Font = new System.Drawing.Font("Segoe UI", 8F);
            this.lblAppName.Location = new System.Drawing.Point(14, 26);
            this.lblAppName.Name = "lblAppName";
            this.lblAppName.Size = new System.Drawing.Size(70, 19);
            this.lblAppName.TabIndex = 8;
            this.lblAppName.Text = "app name";
            // 
            // txtAppName
            // 
            this.txtAppName.Font = new System.Drawing.Font("Consolas", 8F);
            this.txtAppName.Location = new System.Drawing.Point(88, 24);
            this.txtAppName.Name = "txtAppName";
            this.txtAppName.Size = new System.Drawing.Size(158, 23);
            this.txtAppName.TabIndex = 9;
            this.txtAppName.Text = "MyApp";
            // 
            // gbAuth
            // 
            this.gbAuth.Controls.Add(this.lblHwid);
            this.gbAuth.Controls.Add(this.txtHwid);
            this.gbAuth.Controls.Add(this.lblLicense);
            this.gbAuth.Controls.Add(this.txtLicense);
            this.gbAuth.Controls.Add(this.btnInit);
            this.gbAuth.Controls.Add(this.btnLogin);
            this.gbAuth.Font = new System.Drawing.Font("Segoe UI", 8F, System.Drawing.FontStyle.Bold);
            this.gbAuth.Location = new System.Drawing.Point(20, 236);
            this.gbAuth.Name = "gbAuth";
            this.gbAuth.Size = new System.Drawing.Size(460, 112);
            this.gbAuth.TabIndex = 3;
            this.gbAuth.TabStop = false;
            this.gbAuth.Text = "②  Auth — HWID = WindowsIdentity.GetCurrent().User.Value (S-1-5-21-...)";
            // 
            // lblHwid
            // 
            this.lblHwid.AutoSize = true;
            this.lblHwid.Font = new System.Drawing.Font("Segoe UI", 7F);
            this.lblHwid.ForeColor = System.Drawing.Color.Gray;
            this.lblHwid.Location = new System.Drawing.Point(14, 28);
            this.lblHwid.Name = "lblHwid";
            this.lblHwid.Size = new System.Drawing.Size(68, 15);
            this.lblHwid.TabIndex = 0;
            this.lblHwid.Text = "hwid (auto)";
            // 
            // txtHwid
            // 
            this.txtHwid.BackColor = System.Drawing.Color.FromArgb(((int)(((byte)(240)))), ((int)(((byte)(240)))), ((int)(((byte)(240)))));
            this.txtHwid.Font = new System.Drawing.Font("Consolas", 7F);
            this.txtHwid.Location = new System.Drawing.Point(88, 26);
            this.txtHwid.Name = "txtHwid";
            this.txtHwid.ReadOnly = true;
            this.txtHwid.Size = new System.Drawing.Size(360, 21);
            this.txtHwid.TabIndex = 1;
            // 
            // lblLicense
            // 
            this.lblLicense.AutoSize = true;
            this.lblLicense.Font = new System.Drawing.Font("Segoe UI", 8F);
            this.lblLicense.Location = new System.Drawing.Point(14, 54);
            this.lblLicense.Name = "lblLicense";
            this.lblLicense.Size = new System.Drawing.Size(122, 19);
            this.lblLicense.TabIndex = 2;
            this.lblLicense.Text = "license RAFF-XXXX";
            // 
            // txtLicense
            // 
            this.txtLicense.Font = new System.Drawing.Font("Consolas", 9F, System.Drawing.FontStyle.Bold);
            this.txtLicense.Location = new System.Drawing.Point(88, 52);
            this.txtLicense.Name = "txtLicense";
            this.txtLicense.Size = new System.Drawing.Size(260, 25);
            this.txtLicense.TabIndex = 3;
            this.txtLicense.Text = "RAFF-XXXX-XXXX-XXXX-XXXX";
            // 
            // btnInit
            // 
            this.btnInit.BackColor = System.Drawing.Color.FromArgb(((int)(((byte)(106)))), ((int)(((byte)(13)))), ((int)(((byte)(173)))));
            this.btnInit.FlatStyle = System.Windows.Forms.FlatStyle.Flat;
            this.btnInit.Font = new System.Drawing.Font("Segoe UI", 8F, System.Drawing.FontStyle.Bold);
            this.btnInit.ForeColor = System.Drawing.Color.White;
            this.btnInit.Location = new System.Drawing.Point(354, 52);
            this.btnInit.Name = "btnInit";
            this.btnInit.Size = new System.Drawing.Size(44, 22);
            this.btnInit.TabIndex = 4;
            this.btnInit.Text = "Init";
            this.btnInit.UseVisualStyleBackColor = false;
            this.btnInit.Click += new System.EventHandler(this.btnInit_Click);
            // 
            // btnLogin
            // 
            this.btnLogin.BackColor = System.Drawing.Color.FromArgb(((int)(((byte)(52)))), ((int)(((byte)(152)))), ((int)(((byte)(219)))));
            this.btnLogin.FlatStyle = System.Windows.Forms.FlatStyle.Flat;
            this.btnLogin.Font = new System.Drawing.Font("Segoe UI", 9F, System.Drawing.FontStyle.Bold);
            this.btnLogin.ForeColor = System.Drawing.Color.White;
            this.btnLogin.Location = new System.Drawing.Point(404, 52);
            this.btnLogin.Name = "btnLogin";
            this.btnLogin.Size = new System.Drawing.Size(44, 22);
            this.btnLogin.TabIndex = 5;
            this.btnLogin.Text = "Go";
            this.btnLogin.UseVisualStyleBackColor = false;
            this.btnLogin.Click += new System.EventHandler(this.btnLogin_Click);
            // 
            // lblStatus
            // 
            this.lblStatus.AutoSize = true;
            this.lblStatus.Font = new System.Drawing.Font("Segoe UI", 9F, System.Drawing.FontStyle.Bold);
            this.lblStatus.ForeColor = System.Drawing.Color.Gray;
            this.lblStatus.Location = new System.Drawing.Point(18, 358);
            this.lblStatus.Name = "lblStatus";
            this.lblStatus.Size = new System.Drawing.Size(347, 20);
            this.lblStatus.TabIndex = 4;
            this.lblStatus.Text = "Status: idle — copy from /details, then Init → Go";
            // 
            // txtLog
            // 
            this.txtLog.BackColor = System.Drawing.Color.FromArgb(((int)(((byte)(15)))), ((int)(((byte)(15)))), ((int)(((byte)(18)))));
            this.txtLog.Font = new System.Drawing.Font("Consolas", 7F);
            this.txtLog.ForeColor = System.Drawing.Color.FromArgb(((int)(((byte)(0)))), ((int)(((byte)(255)))), ((int)(((byte)(127)))));
            this.txtLog.Location = new System.Drawing.Point(20, 380);
            this.txtLog.Multiline = true;
            this.txtLog.Name = "txtLog";
            this.txtLog.ReadOnly = true;
            this.txtLog.ScrollBars = System.Windows.Forms.ScrollBars.Vertical;
            this.txtLog.Size = new System.Drawing.Size(460, 78);
            this.txtLog.TabIndex = 5;
            this.txtLog.Text = "[ELLEN AUTH] Ready — Project Raff v2.3";
            // 
            // linkInvite
            // 
            this.linkInvite.AutoSize = true;
            this.linkInvite.Font = new System.Drawing.Font("Segoe UI", 7F);
            this.linkInvite.LinkColor = System.Drawing.Color.FromArgb(((int)(((byte)(106)))), ((int)(((byte)(13)))), ((int)(((byte)(173)))));
            this.linkInvite.Location = new System.Drawing.Point(20, 464);
            this.linkInvite.Name = "linkInvite";
            this.linkInvite.Size = new System.Drawing.Size(376, 15);
            this.linkInvite.TabIndex = 6;
            this.linkInvite.TabStop = true;
            this.linkInvite.Text = "Invite ELLEN AUTH  •  Support  •  github.com/tilaksingha/RAFF_AUTH";
            this.linkInvite.Click += new System.EventHandler(this.linkInvite_Click);
            // 
            // Form1
            // 
            this.ClientSize = new System.Drawing.Size(500, 484);
            this.Controls.Add(this.lblTitle);
            this.Controls.Add(this.lblSub);
            this.Controls.Add(this.gbConfig);
            this.Controls.Add(this.gbAuth);
            this.Controls.Add(this.lblStatus);
            this.Controls.Add(this.txtLog);
            this.Controls.Add(this.linkInvite);
            this.FormBorderStyle = System.Windows.Forms.FormBorderStyle.FixedSingle;
            this.MaximizeBox = false;
            this.Name = "Form1";
            this.StartPosition = System.Windows.Forms.FormStartPosition.CenterScreen;
            this.Text = "ELLEN AUTH — Project Raff — Windows Forms (.NET Framework) Example";
            this.Load += new System.EventHandler(this.Form1_Load);
            this.gbConfig.ResumeLayout(false);
            this.gbConfig.PerformLayout();
            this.gbAuth.ResumeLayout(false);
            this.gbAuth.PerformLayout();
            this.ResumeLayout(false);
            this.PerformLayout();

        }
    }
}
