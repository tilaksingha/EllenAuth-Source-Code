namespace EllenAuth_Examples_C__Forms_Simple
{
    partial class Form1
    {
        private System.ComponentModel.IContainer components = null;

        private System.Windows.Forms.Label lblTitle;
        private System.Windows.Forms.Label lblSub;
        private System.Windows.Forms.TabControl tabAuth;
        private System.Windows.Forms.TabPage tabAuthPage;
        private System.Windows.Forms.TabPage tabDashboard;
        private System.Windows.Forms.TabPage tabVars;
        private System.Windows.Forms.TabPage tabChat;
        // Auth tab controls
        private System.Windows.Forms.Label lblUsernameLogin;
        private System.Windows.Forms.TextBox txtUsernameLogin;
        private System.Windows.Forms.Label lblPasswordLogin;
        private System.Windows.Forms.TextBox txtPasswordLogin;
        private System.Windows.Forms.Button btnLogin;
        private System.Windows.Forms.Label lblUsernameReg;
        private System.Windows.Forms.TextBox txtUsernameReg;
        private System.Windows.Forms.Label lblPasswordReg;
        private System.Windows.Forms.TextBox txtPasswordReg;
        private System.Windows.Forms.Label lblKeyReg;
        private System.Windows.Forms.TextBox txtKeyReg;
        private System.Windows.Forms.Button btnRegister;
        private System.Windows.Forms.Label lblLicenseOnly;
        private System.Windows.Forms.TextBox txtLicenseOnly;
        private System.Windows.Forms.Button btnLicenseOnly;
        // Dashboard tab controls
        private System.Windows.Forms.Label lblDashUsername;
        private System.Windows.Forms.Label lblDashUsernameVal;
        private System.Windows.Forms.Label lblDashSub;
        private System.Windows.Forms.Label lblDashSubVal;
        private System.Windows.Forms.Label lblDashExpiry;
        private System.Windows.Forms.Label lblDashExpiryVal;
        private System.Windows.Forms.Label lblDashHwid;
        private System.Windows.Forms.Label lblDashHwidVal;
        private System.Windows.Forms.Label lblDashToken;
        private System.Windows.Forms.TextBox txtDashToken;
        private System.Windows.Forms.Button btnLogOut;
        private System.Windows.Forms.Button btnChangeUser;
        private System.Windows.Forms.Button btnSelfBan;
        private System.Windows.Forms.Button btnFetchOnline;
        // Vars tab controls
        private System.Windows.Forms.Label lblVarId;
        private System.Windows.Forms.TextBox txtVarId;
        private System.Windows.Forms.Button btnGetVar;
        private System.Windows.Forms.Label lblVarResult;
        private System.Windows.Forms.Label lblUserVarKey;
        private System.Windows.Forms.TextBox txtUserVarKey;
        private System.Windows.Forms.Label lblUserVarValue;
        private System.Windows.Forms.TextBox txtUserVarValue;
        private System.Windows.Forms.Button btnSetUserVar;
        private System.Windows.Forms.Button btnGetUserVar;
        private System.Windows.Forms.Label lblFileId;
        private System.Windows.Forms.TextBox txtFileId;
        private System.Windows.Forms.Button btnDownloadFile;
        private System.Windows.Forms.Button btnWebhookTest;
        // Chat tab controls
        private System.Windows.Forms.Label lblChannel;
        private System.Windows.Forms.TextBox txtChannel;
        private System.Windows.Forms.ListBox lstChatLog;
        private System.Windows.Forms.TextBox txtChatInput;
        private System.Windows.Forms.Button btnChatSend;
        private System.Windows.Forms.Button btnChatRefresh;
        private System.Windows.Forms.Label lblStatus;

        protected override void Dispose(bool disposing)
        {
            if (disposing && (components != null))
            {
                components.Dispose();
            }
            base.Dispose(disposing);
        }

        #region Windows Form Designer generated code

        private void InitializeComponent()
        {
            this.lblTitle = new System.Windows.Forms.Label();
            this.lblSub = new System.Windows.Forms.Label();
            this.tabAuth = new System.Windows.Forms.TabControl();
            this.tabAuthPage = new System.Windows.Forms.TabPage();
            this.lblUsernameLogin = new System.Windows.Forms.Label();
            this.txtUsernameLogin = new System.Windows.Forms.TextBox();
            this.lblPasswordLogin = new System.Windows.Forms.Label();
            this.txtPasswordLogin = new System.Windows.Forms.TextBox();
            this.btnLogin = new System.Windows.Forms.Button();
            this.lblUsernameReg = new System.Windows.Forms.Label();
            this.txtUsernameReg = new System.Windows.Forms.TextBox();
            this.lblPasswordReg = new System.Windows.Forms.Label();
            this.txtPasswordReg = new System.Windows.Forms.TextBox();
            this.lblKeyReg = new System.Windows.Forms.Label();
            this.txtKeyReg = new System.Windows.Forms.TextBox();
            this.btnRegister = new System.Windows.Forms.Button();
            this.lblLicenseOnly = new System.Windows.Forms.Label();
            this.txtLicenseOnly = new System.Windows.Forms.TextBox();
            this.btnLicenseOnly = new System.Windows.Forms.Button();
            this.tabDashboard = new System.Windows.Forms.TabPage();
            this.lblDashUsername = new System.Windows.Forms.Label();
            this.lblDashUsernameVal = new System.Windows.Forms.Label();
            this.lblDashSub = new System.Windows.Forms.Label();
            this.lblDashSubVal = new System.Windows.Forms.Label();
            this.lblDashExpiry = new System.Windows.Forms.Label();
            this.lblDashExpiryVal = new System.Windows.Forms.Label();
            this.lblDashHwid = new System.Windows.Forms.Label();
            this.lblDashHwidVal = new System.Windows.Forms.Label();
            this.lblDashToken = new System.Windows.Forms.Label();
            this.txtDashToken = new System.Windows.Forms.TextBox();
            this.btnLogOut = new System.Windows.Forms.Button();
            this.btnChangeUser = new System.Windows.Forms.Button();
            this.btnSelfBan = new System.Windows.Forms.Button();
            this.btnFetchOnline = new System.Windows.Forms.Button();
            this.tabVars = new System.Windows.Forms.TabPage();
            this.lblVarId = new System.Windows.Forms.Label();
            this.txtVarId = new System.Windows.Forms.TextBox();
            this.btnGetVar = new System.Windows.Forms.Button();
            this.lblVarResult = new System.Windows.Forms.Label();
            this.lblUserVarKey = new System.Windows.Forms.Label();
            this.txtUserVarKey = new System.Windows.Forms.TextBox();
            this.lblUserVarValue = new System.Windows.Forms.Label();
            this.txtUserVarValue = new System.Windows.Forms.TextBox();
            this.btnSetUserVar = new System.Windows.Forms.Button();
            this.btnGetUserVar = new System.Windows.Forms.Button();
            this.lblFileId = new System.Windows.Forms.Label();
            this.txtFileId = new System.Windows.Forms.TextBox();
            this.btnDownloadFile = new System.Windows.Forms.Button();
            this.btnWebhookTest = new System.Windows.Forms.Button();
            this.tabChat = new System.Windows.Forms.TabPage();
            this.lblChannel = new System.Windows.Forms.Label();
            this.txtChannel = new System.Windows.Forms.TextBox();
            this.lstChatLog = new System.Windows.Forms.ListBox();
            this.txtChatInput = new System.Windows.Forms.TextBox();
            this.btnChatSend = new System.Windows.Forms.Button();
            this.btnChatRefresh = new System.Windows.Forms.Button();
            this.lblStatus = new System.Windows.Forms.Label();
            this.tabAuth.SuspendLayout();
            this.tabAuthPage.SuspendLayout();
            this.tabDashboard.SuspendLayout();
            this.tabVars.SuspendLayout();
            this.tabChat.SuspendLayout();
            this.SuspendLayout();
            // 
            // lblTitle
            // 
            this.lblTitle.AutoSize = true;
            this.lblTitle.Font = new System.Drawing.Font("Segoe UI", 13F, System.Drawing.FontStyle.Bold);
            this.lblTitle.ForeColor = System.Drawing.Color.FromArgb(((int)(((byte)(106)))), ((int)(((byte)(13)))), ((int)(((byte)(173)))));
            this.lblTitle.Location = new System.Drawing.Point(14, 9);
            this.lblTitle.Name = "lblTitle";
            this.lblTitle.Size = new System.Drawing.Size(285, 30);
            this.lblTitle.TabIndex = 0;
            this.lblTitle.Text = "ELLEN AUTH — Full Demo";
            // 
            // lblSub
            // 
            this.lblSub.AutoSize = true;
            this.lblSub.Font = new System.Drawing.Font("Segoe UI", 7F);
            this.lblSub.ForeColor = System.Drawing.Color.Gray;
            this.lblSub.Location = new System.Drawing.Point(16, 38);
            this.lblSub.Name = "lblSub";
            this.lblSub.Size = new System.Drawing.Size(268, 15);
            this.lblSub.TabIndex = 1;
            this.lblSub.Text = "init on load • 4 tabs: Auth / Dashboard / Vars / Chat";
            // 
            // tabAuth
            // 
            this.tabAuth.Controls.Add(this.tabAuthPage);
            this.tabAuth.Controls.Add(this.tabDashboard);
            this.tabAuth.Controls.Add(this.tabVars);
            this.tabAuth.Controls.Add(this.tabChat);
            this.tabAuth.Font = new System.Drawing.Font("Segoe UI", 7.5F, System.Drawing.FontStyle.Bold);
            this.tabAuth.Location = new System.Drawing.Point(12, 58);
            this.tabAuth.Name = "tabAuth";
            this.tabAuth.SelectedIndex = 0;
            this.tabAuth.Size = new System.Drawing.Size(460, 380);
            this.tabAuth.TabIndex = 2;
            // 
            // tabAuthPage
            // 
            this.tabAuthPage.BackColor = System.Drawing.Color.White;
            this.tabAuthPage.Controls.Add(this.lblUsernameLogin);
            this.tabAuthPage.Controls.Add(this.txtUsernameLogin);
            this.tabAuthPage.Controls.Add(this.lblPasswordLogin);
            this.tabAuthPage.Controls.Add(this.txtPasswordLogin);
            this.tabAuthPage.Controls.Add(this.btnLogin);
            this.tabAuthPage.Controls.Add(this.lblUsernameReg);
            this.tabAuthPage.Controls.Add(this.txtUsernameReg);
            this.tabAuthPage.Controls.Add(this.lblPasswordReg);
            this.tabAuthPage.Controls.Add(this.txtPasswordReg);
            this.tabAuthPage.Controls.Add(this.lblKeyReg);
            this.tabAuthPage.Controls.Add(this.txtKeyReg);
            this.tabAuthPage.Controls.Add(this.btnRegister);
            this.tabAuthPage.Controls.Add(this.lblLicenseOnly);
            this.tabAuthPage.Controls.Add(this.txtLicenseOnly);
            this.tabAuthPage.Controls.Add(this.btnLicenseOnly);
            this.tabAuthPage.Location = new System.Drawing.Point(4, 26);
            this.tabAuthPage.Name = "tabAuthPage";
            this.tabAuthPage.Padding = new System.Windows.Forms.Padding(8);
            this.tabAuthPage.Size = new System.Drawing.Size(452, 350);
            this.tabAuthPage.TabIndex = 0;
            this.tabAuthPage.Text = "Auth";
            // 
            // lblUsernameLogin
            // 
            this.lblUsernameLogin.AutoSize = true;
            this.lblUsernameLogin.Font = new System.Drawing.Font("Segoe UI", 7F);
            this.lblUsernameLogin.Location = new System.Drawing.Point(10, 10);
            this.lblUsernameLogin.Name = "lblUsernameLogin";
            this.lblUsernameLogin.Size = new System.Drawing.Size(67, 15);
            this.lblUsernameLogin.TabIndex = 0;
            this.lblUsernameLogin.Text = "Username";
            // 
            // txtUsernameLogin
            // 
            this.txtUsernameLogin.Font = new System.Drawing.Font("Consolas", 8F);
            this.txtUsernameLogin.Location = new System.Drawing.Point(10, 26);
            this.txtUsernameLogin.Name = "txtUsernameLogin";
            this.txtUsernameLogin.Size = new System.Drawing.Size(140, 23);
            this.txtUsernameLogin.TabIndex = 0;
            this.txtUsernameLogin.Text = "testuser1";
            // 
            // lblPasswordLogin
            // 
            this.lblPasswordLogin.AutoSize = true;
            this.lblPasswordLogin.Font = new System.Drawing.Font("Segoe UI", 7F);
            this.lblPasswordLogin.Location = new System.Drawing.Point(162, 10);
            this.lblPasswordLogin.Name = "lblPasswordLogin";
            this.lblPasswordLogin.Size = new System.Drawing.Size(62, 15);
            this.lblPasswordLogin.TabIndex = 1;
            this.lblPasswordLogin.Text = "Password";
            // 
            // txtPasswordLogin
            // 
            this.txtPasswordLogin.Font = new System.Drawing.Font("Consolas", 8F);
            this.txtPasswordLogin.Location = new System.Drawing.Point(162, 26);
            this.txtPasswordLogin.Name = "txtPasswordLogin";
            this.txtPasswordLogin.Size = new System.Drawing.Size(140, 23);
            this.txtPasswordLogin.TabIndex = 1;
            this.txtPasswordLogin.Text = "pass1234";
            this.txtPasswordLogin.UseSystemPasswordChar = true;
            // 
            // btnLogin
            // 
            this.btnLogin.BackColor = System.Drawing.Color.FromArgb(((int)(((byte)(0)))), ((int)(((byte)(128)))), ((int)(((byte)(0)))));
            this.btnLogin.FlatAppearance.BorderSize = 0;
            this.btnLogin.FlatStyle = System.Windows.Forms.FlatStyle.Flat;
            this.btnLogin.Font = new System.Drawing.Font("Segoe UI", 7.5F, System.Drawing.FontStyle.Bold);
            this.btnLogin.ForeColor = System.Drawing.Color.White;
            this.btnLogin.Location = new System.Drawing.Point(314, 26);
            this.btnLogin.Name = "btnLogin";
            this.btnLogin.Size = new System.Drawing.Size(124, 23);
            this.btnLogin.TabIndex = 2;
            this.btnLogin.Text = "Login";
            this.btnLogin.UseVisualStyleBackColor = false;
            this.btnLogin.Click += new System.EventHandler(this.btnLogin_Click);
            // 
            // lblUsernameReg
            // 
            this.lblUsernameReg.AutoSize = true;
            this.lblUsernameReg.Font = new System.Drawing.Font("Segoe UI", 7F);
            this.lblUsernameReg.Location = new System.Drawing.Point(10, 62);
            this.lblUsernameReg.Name = "lblUsernameReg";
            this.lblUsernameReg.Size = new System.Drawing.Size(92, 15);
            this.lblUsernameReg.TabIndex = 3;
            this.lblUsernameReg.Text = "Reg Username";
            // 
            // txtUsernameReg
            // 
            this.txtUsernameReg.Font = new System.Drawing.Font("Consolas", 8F);
            this.txtUsernameReg.Location = new System.Drawing.Point(10, 78);
            this.txtUsernameReg.Name = "txtUsernameReg";
            this.txtUsernameReg.Size = new System.Drawing.Size(140, 23);
            this.txtUsernameReg.TabIndex = 3;
            this.txtUsernameReg.Text = "testuser1";
            // 
            // lblPasswordReg
            // 
            this.lblPasswordReg.AutoSize = true;
            this.lblPasswordReg.Font = new System.Drawing.Font("Segoe UI", 7F);
            this.lblPasswordReg.Location = new System.Drawing.Point(162, 62);
            this.lblPasswordReg.Name = "lblPasswordReg";
            this.lblPasswordReg.Size = new System.Drawing.Size(82, 15);
            this.lblPasswordReg.TabIndex = 4;
            this.lblPasswordReg.Text = "Reg Password";
            // 
            // txtPasswordReg
            // 
            this.txtPasswordReg.Font = new System.Drawing.Font("Consolas", 8F);
            this.txtPasswordReg.Location = new System.Drawing.Point(162, 78);
            this.txtPasswordReg.Name = "txtPasswordReg";
            this.txtPasswordReg.Size = new System.Drawing.Size(140, 23);
            this.txtPasswordReg.TabIndex = 4;
            this.txtPasswordReg.Text = "pass1234";
            this.txtPasswordReg.UseSystemPasswordChar = true;
            // 
            // lblKeyReg
            // 
            this.lblKeyReg.AutoSize = true;
            this.lblKeyReg.Font = new System.Drawing.Font("Segoe UI", 7F);
            this.lblKeyReg.Location = new System.Drawing.Point(10, 110);
            this.lblKeyReg.Name = "lblKeyReg";
            this.lblKeyReg.Size = new System.Drawing.Size(127, 15);
            this.lblKeyReg.TabIndex = 5;
            this.lblKeyReg.Text = "License Key (RAFF-...)";
            // 
            // txtKeyReg
            // 
            this.txtKeyReg.Font = new System.Drawing.Font("Consolas", 7F, System.Drawing.FontStyle.Bold);
            this.txtKeyReg.Location = new System.Drawing.Point(10, 126);
            this.txtKeyReg.Name = "txtKeyReg";
            this.txtKeyReg.Size = new System.Drawing.Size(292, 22);
            this.txtKeyReg.TabIndex = 5;
            this.txtKeyReg.Text = "RAFF-XXXX-XXXX-XXXX-XXXX";
            // 
            // btnRegister
            // 
            this.btnRegister.BackColor = System.Drawing.Color.FromArgb(((int)(((byte)(52)))), ((int)(((byte)(152)))), ((int)(((byte)(219)))));
            this.btnRegister.FlatAppearance.BorderSize = 0;
            this.btnRegister.FlatStyle = System.Windows.Forms.FlatStyle.Flat;
            this.btnRegister.Font = new System.Drawing.Font("Segoe UI", 7.5F, System.Drawing.FontStyle.Bold);
            this.btnRegister.ForeColor = System.Drawing.Color.White;
            this.btnRegister.Location = new System.Drawing.Point(314, 126);
            this.btnRegister.Name = "btnRegister";
            this.btnRegister.Size = new System.Drawing.Size(124, 22);
            this.btnRegister.TabIndex = 6;
            this.btnRegister.Text = "Register";
            this.btnRegister.UseVisualStyleBackColor = false;
            this.btnRegister.Click += new System.EventHandler(this.btnRegister_Click);
            // 
            // lblLicenseOnly
            // 
            this.lblLicenseOnly.AutoSize = true;
            this.lblLicenseOnly.Font = new System.Drawing.Font("Segoe UI", 7F, System.Drawing.FontStyle.Bold);
            this.lblLicenseOnly.ForeColor = System.Drawing.Color.FromArgb(((int)(((byte)(106)))), ((int)(((byte)(13)))), ((int)(((byte)(173)))));
            this.lblLicenseOnly.Location = new System.Drawing.Point(10, 164);
            this.lblLicenseOnly.Name = "lblLicenseOnly";
            this.lblLicenseOnly.Size = new System.Drawing.Size(124, 15);
            this.lblLicenseOnly.TabIndex = 6;
            this.lblLicenseOnly.Text = "License-only (no user)";
            // 
            // txtLicenseOnly
            // 
            this.txtLicenseOnly.Font = new System.Drawing.Font("Consolas", 7F, System.Drawing.FontStyle.Bold);
            this.txtLicenseOnly.Location = new System.Drawing.Point(10, 182);
            this.txtLicenseOnly.Name = "txtLicenseOnly";
            this.txtLicenseOnly.Size = new System.Drawing.Size(292, 22);
            this.txtLicenseOnly.TabIndex = 7;
            this.txtLicenseOnly.Text = "RAFF-XXXX-XXXX-XXXX-XXXX";
            // 
            // btnLicenseOnly
            // 
            this.btnLicenseOnly.BackColor = System.Drawing.Color.FromArgb(((int)(((byte)(142)))), ((int)(((byte)(68)))), ((int)(((byte)(173)))));
            this.btnLicenseOnly.FlatAppearance.BorderSize = 0;
            this.btnLicenseOnly.FlatStyle = System.Windows.Forms.FlatStyle.Flat;
            this.btnLicenseOnly.Font = new System.Drawing.Font("Segoe UI", 7.5F, System.Drawing.FontStyle.Bold);
            this.btnLicenseOnly.ForeColor = System.Drawing.Color.White;
            this.btnLicenseOnly.Location = new System.Drawing.Point(314, 182);
            this.btnLicenseOnly.Name = "btnLicenseOnly";
            this.btnLicenseOnly.Size = new System.Drawing.Size(124, 22);
            this.btnLicenseOnly.TabIndex = 8;
            this.btnLicenseOnly.Text = "License Auth";
            this.btnLicenseOnly.UseVisualStyleBackColor = false;
            this.btnLicenseOnly.Click += new System.EventHandler(this.btnLicenseOnly_Click);
            // 
            // tabDashboard
            // 
            this.tabDashboard.BackColor = System.Drawing.Color.White;
            this.tabDashboard.Controls.Add(this.lblDashUsername);
            this.tabDashboard.Controls.Add(this.lblDashUsernameVal);
            this.tabDashboard.Controls.Add(this.lblDashSub);
            this.tabDashboard.Controls.Add(this.lblDashSubVal);
            this.tabDashboard.Controls.Add(this.lblDashExpiry);
            this.tabDashboard.Controls.Add(this.lblDashExpiryVal);
            this.tabDashboard.Controls.Add(this.lblDashHwid);
            this.tabDashboard.Controls.Add(this.lblDashHwidVal);
            this.tabDashboard.Controls.Add(this.lblDashToken);
            this.tabDashboard.Controls.Add(this.txtDashToken);
            this.tabDashboard.Controls.Add(this.btnLogOut);
            this.tabDashboard.Controls.Add(this.btnChangeUser);
            this.tabDashboard.Controls.Add(this.btnSelfBan);
            this.tabDashboard.Controls.Add(this.btnFetchOnline);
            this.tabDashboard.Location = new System.Drawing.Point(4, 26);
            this.tabDashboard.Name = "tabDashboard";
            this.tabDashboard.Padding = new System.Windows.Forms.Padding(8);
            this.tabDashboard.Size = new System.Drawing.Size(452, 350);
            this.tabDashboard.TabIndex = 1;
            this.tabDashboard.Text = "Dashboard";
            // 
            // lblDashUsername
            // 
            this.lblDashUsername.AutoSize = true;
            this.lblDashUsername.Font = new System.Drawing.Font("Segoe UI", 7F, System.Drawing.FontStyle.Bold);
            this.lblDashUsername.Location = new System.Drawing.Point(10, 12);
            this.lblDashUsername.Name = "lblDashUsername";
            this.lblDashUsername.Size = new System.Drawing.Size(64, 15);
            this.lblDashUsername.TabIndex = 0;
            this.lblDashUsername.Text = "Username:";
            // 
            // lblDashUsernameVal
            // 
            this.lblDashUsernameVal.AutoSize = true;
            this.lblDashUsernameVal.Font = new System.Drawing.Font("Consolas", 8F);
            this.lblDashUsernameVal.Location = new System.Drawing.Point(110, 12);
            this.lblDashUsernameVal.Name = "lblDashUsernameVal";
            this.lblDashUsernameVal.Size = new System.Drawing.Size(22, 15);
            this.lblDashUsernameVal.TabIndex = 1;
            this.lblDashUsernameVal.Text = "—";
            // 
            // lblDashSub
            // 
            this.lblDashSub.AutoSize = true;
            this.lblDashSub.Font = new System.Drawing.Font("Segoe UI", 7F, System.Drawing.FontStyle.Bold);
            this.lblDashSub.Location = new System.Drawing.Point(10, 36);
            this.lblDashSub.Name = "lblDashSub";
            this.lblDashSub.Size = new System.Drawing.Size(76, 15);
            this.lblDashSub.TabIndex = 2;
            this.lblDashSub.Text = "Subscription:";
            // 
            // lblDashSubVal
            // 
            this.lblDashSubVal.AutoSize = true;
            this.lblDashSubVal.Font = new System.Drawing.Font("Consolas", 8F);
            this.lblDashSubVal.Location = new System.Drawing.Point(110, 36);
            this.lblDashSubVal.Name = "lblDashSubVal";
            this.lblDashSubVal.Size = new System.Drawing.Size(22, 15);
            this.lblDashSubVal.TabIndex = 3;
            this.lblDashSubVal.Text = "—";
            // 
            // lblDashExpiry
            // 
            this.lblDashExpiry.AutoSize = true;
            this.lblDashExpiry.Font = new System.Drawing.Font("Segoe UI", 7F, System.Drawing.FontStyle.Bold);
            this.lblDashExpiry.Location = new System.Drawing.Point(10, 60);
            this.lblDashExpiry.Name = "lblDashExpiry";
            this.lblDashExpiry.Size = new System.Drawing.Size(45, 15);
            this.lblDashExpiry.TabIndex = 4;
            this.lblDashExpiry.Text = "Expiry:";
            // 
            // lblDashExpiryVal
            // 
            this.lblDashExpiryVal.AutoSize = true;
            this.lblDashExpiryVal.Font = new System.Drawing.Font("Consolas", 8F);
            this.lblDashExpiryVal.Location = new System.Drawing.Point(110, 60);
            this.lblDashExpiryVal.Name = "lblDashExpiryVal";
            this.lblDashExpiryVal.Size = new System.Drawing.Size(22, 15);
            this.lblDashExpiryVal.TabIndex = 5;
            this.lblDashExpiryVal.Text = "—";
            // 
            // lblDashHwid
            // 
            this.lblDashHwid.AutoSize = true;
            this.lblDashHwid.Font = new System.Drawing.Font("Segoe UI", 7F, System.Drawing.FontStyle.Bold);
            this.lblDashHwid.Location = new System.Drawing.Point(10, 84);
            this.lblDashHwid.Name = "lblDashHwid";
            this.lblDashHwid.Size = new System.Drawing.Size(44, 15);
            this.lblDashHwid.TabIndex = 6;
            this.lblDashHwid.Text = "HWID:";
            // 
            // lblDashHwidVal
            // 
            this.lblDashHwidVal.Font = new System.Drawing.Font("Consolas", 6.5F);
            this.lblDashHwidVal.Location = new System.Drawing.Point(110, 84);
            this.lblDashHwidVal.Name = "lblDashHwidVal";
            this.lblDashHwidVal.Size = new System.Drawing.Size(330, 30);
            this.lblDashHwidVal.TabIndex = 7;
            this.lblDashHwidVal.Text = "—";
            // 
            // lblDashToken
            // 
            this.lblDashToken.AutoSize = true;
            this.lblDashToken.Font = new System.Drawing.Font("Segoe UI", 7F, System.Drawing.FontStyle.Bold);
            this.lblDashToken.Location = new System.Drawing.Point(10, 118);
            this.lblDashToken.Name = "lblDashToken";
            this.lblDashToken.Size = new System.Drawing.Size(92, 15);
            this.lblDashToken.TabIndex = 8;
            this.lblDashToken.Text = "Session Token:";
            // 
            // txtDashToken
            // 
            this.txtDashToken.Font = new System.Drawing.Font("Consolas", 6.5F);
            this.txtDashToken.Location = new System.Drawing.Point(10, 134);
            this.txtDashToken.Multiline = true;
            this.txtDashToken.Name = "txtDashToken";
            this.txtDashToken.ReadOnly = true;
            this.txtDashToken.ScrollBars = System.Windows.Forms.ScrollBars.Vertical;
            this.txtDashToken.Size = new System.Drawing.Size(430, 44);
            this.txtDashToken.TabIndex = 9;
            this.txtDashToken.Text = "— not logged in —";
            // 
            // btnLogOut
            // 
            this.btnLogOut.BackColor = System.Drawing.Color.FromArgb(((int)(((byte)(231)))), ((int)(((byte)(76)))), ((int)(((byte)(60)))));
            this.btnLogOut.FlatAppearance.BorderSize = 0;
            this.btnLogOut.FlatStyle = System.Windows.Forms.FlatStyle.Flat;
            this.btnLogOut.Font = new System.Drawing.Font("Segoe UI", 7F, System.Drawing.FontStyle.Bold);
            this.btnLogOut.ForeColor = System.Drawing.Color.White;
            this.btnLogOut.Location = new System.Drawing.Point(10, 188);
            this.btnLogOut.Name = "btnLogOut";
            this.btnLogOut.Size = new System.Drawing.Size(100, 26);
            this.btnLogOut.TabIndex = 10;
            this.btnLogOut.Text = "Logout";
            this.btnLogOut.UseVisualStyleBackColor = false;
            this.btnLogOut.Click += new System.EventHandler(this.btnLogOut_Click);
            // 
            // btnChangeUser
            // 
            this.btnChangeUser.BackColor = System.Drawing.Color.FromArgb(((int)(((byte)(52)))), ((int)(((byte)(152)))), ((int)(((byte)(219)))));
            this.btnChangeUser.FlatAppearance.BorderSize = 0;
            this.btnChangeUser.FlatStyle = System.Windows.Forms.FlatStyle.Flat;
            this.btnChangeUser.Font = new System.Drawing.Font("Segoe UI", 7F, System.Drawing.FontStyle.Bold);
            this.btnChangeUser.ForeColor = System.Drawing.Color.White;
            this.btnChangeUser.Location = new System.Drawing.Point(120, 188);
            this.btnChangeUser.Name = "btnChangeUser";
            this.btnChangeUser.Size = new System.Drawing.Size(110, 26);
            this.btnChangeUser.TabIndex = 11;
            this.btnChangeUser.Text = "Change Username";
            this.btnChangeUser.UseVisualStyleBackColor = false;
            this.btnChangeUser.Click += new System.EventHandler(this.btnChangeUser_Click);
            // 
            // btnSelfBan
            // 
            this.btnSelfBan.BackColor = System.Drawing.Color.FromArgb(((int)(((byte)(44)))), ((int)(((byte)(62)))), ((int)(((byte)(80)))));
            this.btnSelfBan.FlatAppearance.BorderSize = 0;
            this.btnSelfBan.FlatStyle = System.Windows.Forms.FlatStyle.Flat;
            this.btnSelfBan.Font = new System.Drawing.Font("Segoe UI", 7F, System.Drawing.FontStyle.Bold);
            this.btnSelfBan.ForeColor = System.Drawing.Color.White;
            this.btnSelfBan.Location = new System.Drawing.Point(240, 188);
            this.btnSelfBan.Name = "btnSelfBan";
            this.btnSelfBan.Size = new System.Drawing.Size(90, 26);
            this.btnSelfBan.TabIndex = 12;
            this.btnSelfBan.Text = "Self-Ban";
            this.btnSelfBan.UseVisualStyleBackColor = false;
            this.btnSelfBan.Click += new System.EventHandler(this.btnSelfBan_Click);
            // 
            // btnFetchOnline
            // 
            this.btnFetchOnline.BackColor = System.Drawing.Color.FromArgb(((int)(((byte)(39)))), ((int)(((byte)(174)))), ((int)(((byte)(96)))));
            this.btnFetchOnline.FlatAppearance.BorderSize = 0;
            this.btnFetchOnline.FlatStyle = System.Windows.Forms.FlatStyle.Flat;
            this.btnFetchOnline.Font = new System.Drawing.Font("Segoe UI", 7F, System.Drawing.FontStyle.Bold);
            this.btnFetchOnline.ForeColor = System.Drawing.Color.White;
            this.btnFetchOnline.Location = new System.Drawing.Point(340, 188);
            this.btnFetchOnline.Name = "btnFetchOnline";
            this.btnFetchOnline.Size = new System.Drawing.Size(100, 26);
            this.btnFetchOnline.TabIndex = 13;
            this.btnFetchOnline.Text = "Online Users";
            this.btnFetchOnline.UseVisualStyleBackColor = false;
            this.btnFetchOnline.Click += new System.EventHandler(this.btnFetchOnline_Click);
            // 
            // tabVars
            // 
            this.tabVars.BackColor = System.Drawing.Color.White;
            this.tabVars.Controls.Add(this.lblVarId);
            this.tabVars.Controls.Add(this.txtVarId);
            this.tabVars.Controls.Add(this.btnGetVar);
            this.tabVars.Controls.Add(this.lblVarResult);
            this.tabVars.Controls.Add(this.lblUserVarKey);
            this.tabVars.Controls.Add(this.txtUserVarKey);
            this.tabVars.Controls.Add(this.lblUserVarValue);
            this.tabVars.Controls.Add(this.txtUserVarValue);
            this.tabVars.Controls.Add(this.btnSetUserVar);
            this.tabVars.Controls.Add(this.btnGetUserVar);
            this.tabVars.Controls.Add(this.lblFileId);
            this.tabVars.Controls.Add(this.txtFileId);
            this.tabVars.Controls.Add(this.btnDownloadFile);
            this.tabVars.Controls.Add(this.btnWebhookTest);
            this.tabVars.Location = new System.Drawing.Point(4, 26);
            this.tabVars.Name = "tabVars";
            this.tabVars.Padding = new System.Windows.Forms.Padding(8);
            this.tabVars.Size = new System.Drawing.Size(452, 350);
            this.tabVars.TabIndex = 2;
            this.tabVars.Text = "Variables & Files";
            // 
            // lblVarId
            // 
            this.lblVarId.AutoSize = true;
            this.lblVarId.Font = new System.Drawing.Font("Segoe UI", 7F);
            this.lblVarId.Location = new System.Drawing.Point(10, 10);
            this.lblVarId.Name = "lblVarId";
            this.lblVarId.Size = new System.Drawing.Size(117, 15);
            this.lblVarId.TabIndex = 0;
            this.lblVarId.Text = "Global Var ID (var)";
            // 
            // txtVarId
            // 
            this.txtVarId.Font = new System.Drawing.Font("Consolas", 8F);
            this.txtVarId.Location = new System.Drawing.Point(10, 26);
            this.txtVarId.Name = "txtVarId";
            this.txtVarId.Size = new System.Drawing.Size(220, 23);
            this.txtVarId.TabIndex = 0;
            this.txtVarId.Text = "announcement";
            // 
            // btnGetVar
            // 
            this.btnGetVar.BackColor = System.Drawing.Color.FromArgb(((int)(((byte)(52)))), ((int)(((byte)(152)))), ((int)(((byte)(219)))));
            this.btnGetVar.FlatAppearance.BorderSize = 0;
            this.btnGetVar.FlatStyle = System.Windows.Forms.FlatStyle.Flat;
            this.btnGetVar.Font = new System.Drawing.Font("Segoe UI", 7F, System.Drawing.FontStyle.Bold);
            this.btnGetVar.ForeColor = System.Drawing.Color.White;
            this.btnGetVar.Location = new System.Drawing.Point(240, 26);
            this.btnGetVar.Name = "btnGetVar";
            this.btnGetVar.Size = new System.Drawing.Size(90, 23);
            this.btnGetVar.TabIndex = 1;
            this.btnGetVar.Text = "Get Var";
            this.btnGetVar.UseVisualStyleBackColor = false;
            this.btnGetVar.Click += new System.EventHandler(this.btnGetVar_Click);
            // 
            // lblVarResult
            // 
            this.lblVarResult.Font = new System.Drawing.Font("Consolas", 7F);
            this.lblVarResult.ForeColor = System.Drawing.Color.Gray;
            this.lblVarResult.Location = new System.Drawing.Point(10, 52);
            this.lblVarResult.Name = "lblVarResult";
            this.lblVarResult.Size = new System.Drawing.Size(430, 32);
            this.lblVarResult.TabIndex = 2;
            this.lblVarResult.Text = "Result: —";
            // 
            // lblUserVarKey
            // 
            this.lblUserVarKey.AutoSize = true;
            this.lblUserVarKey.Font = new System.Drawing.Font("Segoe UI", 7F);
            this.lblUserVarKey.Location = new System.Drawing.Point(10, 90);
            this.lblUserVarKey.Name = "lblUserVarKey";
            this.lblUserVarKey.Size = new System.Drawing.Size(90, 15);
            this.lblUserVarKey.TabIndex = 3;
            this.lblUserVarKey.Text = "User Var (setvar)";
            // 
            // txtUserVarKey
            // 
            this.txtUserVarKey.Font = new System.Drawing.Font("Consolas", 8F);
            this.txtUserVarKey.Location = new System.Drawing.Point(10, 106);
            this.txtUserVarKey.Name = "txtUserVarKey";
            this.txtUserVarKey.Size = new System.Drawing.Size(150, 23);
            this.txtUserVarKey.TabIndex = 2;
            this.txtUserVarKey.Text = "myvar";
            // 
            // lblUserVarValue
            // 
            this.lblUserVarValue.AutoSize = true;
            this.lblUserVarValue.Font = new System.Drawing.Font("Segoe UI", 7F);
            this.lblUserVarValue.Location = new System.Drawing.Point(170, 90);
            this.lblUserVarValue.Name = "lblUserVarValue";
            this.lblUserVarValue.Size = new System.Drawing.Size(38, 15);
            this.lblUserVarValue.TabIndex = 4;
            this.lblUserVarValue.Text = "Value";
            // 
            // txtUserVarValue
            // 
            this.txtUserVarValue.Font = new System.Drawing.Font("Consolas", 8F);
            this.txtUserVarValue.Location = new System.Drawing.Point(170, 106);
            this.txtUserVarValue.Name = "txtUserVarValue";
            this.txtUserVarValue.Size = new System.Drawing.Size(160, 23);
            this.txtUserVarValue.TabIndex = 3;
            this.txtUserVarValue.Text = "hello123";
            // 
            // btnSetUserVar
            // 
            this.btnSetUserVar.BackColor = System.Drawing.Color.FromArgb(((int)(((byte)(39)))), ((int)(((byte)(174)))), ((int)(((byte)(96)))));
            this.btnSetUserVar.FlatAppearance.BorderSize = 0;
            this.btnSetUserVar.FlatStyle = System.Windows.Forms.FlatStyle.Flat;
            this.btnSetUserVar.Font = new System.Drawing.Font("Segoe UI", 6.5F, System.Drawing.FontStyle.Bold);
            this.btnSetUserVar.ForeColor = System.Drawing.Color.White;
            this.btnSetUserVar.Location = new System.Drawing.Point(340, 106);
            this.btnSetUserVar.Name = "btnSetUserVar";
            this.btnSetUserVar.Size = new System.Drawing.Size(48, 23);
            this.btnSetUserVar.TabIndex = 4;
            this.btnSetUserVar.Text = "Set";
            this.btnSetUserVar.UseVisualStyleBackColor = false;
            this.btnSetUserVar.Click += new System.EventHandler(this.btnSetUserVar_Click);
            // 
            // btnGetUserVar
            // 
            this.btnGetUserVar.BackColor = System.Drawing.Color.FromArgb(((int)(((byte)(142)))), ((int)(((byte)(68)))), ((int)(((byte)(173)))));
            this.btnGetUserVar.FlatAppearance.BorderSize = 0;
            this.btnGetUserVar.FlatStyle = System.Windows.Forms.FlatStyle.Flat;
            this.btnGetUserVar.Font = new System.Drawing.Font("Segoe UI", 6.5F, System.Drawing.FontStyle.Bold);
            this.btnGetUserVar.ForeColor = System.Drawing.Color.White;
            this.btnGetUserVar.Location = new System.Drawing.Point(392, 106);
            this.btnGetUserVar.Name = "btnGetUserVar";
            this.btnGetUserVar.Size = new System.Drawing.Size(48, 23);
            this.btnGetUserVar.TabIndex = 5;
            this.btnGetUserVar.Text = "Get";
            this.btnGetUserVar.UseVisualStyleBackColor = false;
            this.btnGetUserVar.Click += new System.EventHandler(this.btnGetUserVar_Click);
            // 
            // lblFileId
            // 
            this.lblFileId.AutoSize = true;
            this.lblFileId.Font = new System.Drawing.Font("Segoe UI", 7F);
            this.lblFileId.Location = new System.Drawing.Point(10, 142);
            this.lblFileId.Name = "lblFileId";
            this.lblFileId.Size = new System.Drawing.Size(68, 15);
            this.lblFileId.TabIndex = 6;
            this.lblFileId.Text = "File ID / var";
            // 
            // txtFileId
            // 
            this.txtFileId.Font = new System.Drawing.Font("Consolas", 8F);
            this.txtFileId.Location = new System.Drawing.Point(10, 158);
            this.txtFileId.Name = "txtFileId";
            this.txtFileId.Size = new System.Drawing.Size(220, 23);
            this.txtFileId.TabIndex = 6;
            this.txtFileId.Text = "file_demo";
            // 
            // btnDownloadFile
            // 
            this.btnDownloadFile.BackColor = System.Drawing.Color.FromArgb(((int)(((byte)(44)))), ((int)(((byte)(62)))), ((int)(((byte)(80)))));
            this.btnDownloadFile.FlatAppearance.BorderSize = 0;
            this.btnDownloadFile.FlatStyle = System.Windows.Forms.FlatStyle.Flat;
            this.btnDownloadFile.Font = new System.Drawing.Font("Segoe UI", 7F, System.Drawing.FontStyle.Bold);
            this.btnDownloadFile.ForeColor = System.Drawing.Color.White;
            this.btnDownloadFile.Location = new System.Drawing.Point(240, 158);
            this.btnDownloadFile.Name = "btnDownloadFile";
            this.btnDownloadFile.Size = new System.Drawing.Size(90, 23);
            this.btnDownloadFile.TabIndex = 7;
            this.btnDownloadFile.Text = "Download";
            this.btnDownloadFile.UseVisualStyleBackColor = false;
            this.btnDownloadFile.Click += new System.EventHandler(this.btnDownloadFile_Click);
            // 
            // btnWebhookTest
            // 
            this.btnWebhookTest.BackColor = System.Drawing.Color.FromArgb(((int)(((byte)(230)))), ((int)(((byte)(126)))), ((int)(((byte)(34)))));
            this.btnWebhookTest.FlatAppearance.BorderSize = 0;
            this.btnWebhookTest.FlatStyle = System.Windows.Forms.FlatStyle.Flat;
            this.btnWebhookTest.Font = new System.Drawing.Font("Segoe UI", 7F, System.Drawing.FontStyle.Bold);
            this.btnWebhookTest.ForeColor = System.Drawing.Color.White;
            this.btnWebhookTest.Location = new System.Drawing.Point(340, 158);
            this.btnWebhookTest.Name = "btnWebhookTest";
            this.btnWebhookTest.Size = new System.Drawing.Size(100, 23);
            this.btnWebhookTest.TabIndex = 8;
            this.btnWebhookTest.Text = "Test Webhook";
            this.btnWebhookTest.UseVisualStyleBackColor = false;
            this.btnWebhookTest.Click += new System.EventHandler(this.btnWebhookTest_Click);
            // 
            // tabChat
            // 
            this.tabChat.BackColor = System.Drawing.Color.White;
            this.tabChat.Controls.Add(this.lblChannel);
            this.tabChat.Controls.Add(this.txtChannel);
            this.tabChat.Controls.Add(this.lstChatLog);
            this.tabChat.Controls.Add(this.txtChatInput);
            this.tabChat.Controls.Add(this.btnChatSend);
            this.tabChat.Controls.Add(this.btnChatRefresh);
            this.tabChat.Location = new System.Drawing.Point(4, 26);
            this.tabChat.Name = "tabChat";
            this.tabChat.Padding = new System.Windows.Forms.Padding(8);
            this.tabChat.Size = new System.Drawing.Size(452, 350);
            this.tabChat.TabIndex = 3;
            this.tabChat.Text = "Chat";
            // 
            // lblChannel
            // 
            this.lblChannel.AutoSize = true;
            this.lblChannel.Font = new System.Drawing.Font("Segoe UI", 7F);
            this.lblChannel.Location = new System.Drawing.Point(10, 10);
            this.lblChannel.Name = "lblChannel";
            this.lblChannel.Size = new System.Drawing.Size(52, 15);
            this.lblChannel.TabIndex = 0;
            this.lblChannel.Text = "Channel";
            // 
            // txtChannel
            // 
            this.txtChannel.Font = new System.Drawing.Font("Consolas", 8F);
            this.txtChannel.Location = new System.Drawing.Point(10, 26);
            this.txtChannel.Name = "txtChannel";
            this.txtChannel.Size = new System.Drawing.Size(120, 23);
            this.txtChannel.TabIndex = 0;
            this.txtChannel.Text = "general";
            // 
            // lstChatLog
            // 
            this.lstChatLog.Font = new System.Drawing.Font("Consolas", 7F);
            this.lstChatLog.FormattingEnabled = true;
            this.lstChatLog.ItemHeight = 14;
            this.lstChatLog.Location = new System.Drawing.Point(10, 56);
            this.lstChatLog.Name = "lstChatLog";
            this.lstChatLog.Size = new System.Drawing.Size(430, 214);
            this.lstChatLog.TabIndex = 1;
            // 
            // txtChatInput
            // 
            this.txtChatInput.Font = new System.Drawing.Font("Consolas", 8F);
            this.txtChatInput.Location = new System.Drawing.Point(10, 282);
            this.txtChatInput.Name = "txtChatInput";
            this.txtChatInput.Size = new System.Drawing.Size(260, 23);
            this.txtChatInput.TabIndex = 2;
            this.txtChatInput.Text = "Hello from WinForms!";
            // 
            // btnChatSend
            // 
            this.btnChatSend.BackColor = System.Drawing.Color.FromArgb(((int)(((byte)(39)))), ((int)(((byte)(174)))), ((int)(((byte)(96)))));
            this.btnChatSend.FlatAppearance.BorderSize = 0;
            this.btnChatSend.FlatStyle = System.Windows.Forms.FlatStyle.Flat;
            this.btnChatSend.Font = new System.Drawing.Font("Segoe UI", 7.5F, System.Drawing.FontStyle.Bold);
            this.btnChatSend.ForeColor = System.Drawing.Color.White;
            this.btnChatSend.Location = new System.Drawing.Point(280, 282);
            this.btnChatSend.Name = "btnChatSend";
            this.btnChatSend.Size = new System.Drawing.Size(80, 23);
            this.btnChatSend.TabIndex = 3;
            this.btnChatSend.Text = "Send";
            this.btnChatSend.UseVisualStyleBackColor = false;
            this.btnChatSend.Click += new System.EventHandler(this.btnChatSend_Click);
            // 
            // btnChatRefresh
            // 
            this.btnChatRefresh.BackColor = System.Drawing.Color.FromArgb(((int)(((byte)(52)))), ((int)(((byte)(152)))), ((int)(((byte)(219)))));
            this.btnChatRefresh.FlatAppearance.BorderSize = 0;
            this.btnChatRefresh.FlatStyle = System.Windows.Forms.FlatStyle.Flat;
            this.btnChatRefresh.Font = new System.Drawing.Font("Segoe UI", 7.5F, System.Drawing.FontStyle.Bold);
            this.btnChatRefresh.ForeColor = System.Drawing.Color.White;
            this.btnChatRefresh.Location = new System.Drawing.Point(366, 282);
            this.btnChatRefresh.Name = "btnChatRefresh";
            this.btnChatRefresh.Size = new System.Drawing.Size(74, 23);
            this.btnChatRefresh.TabIndex = 4;
            this.btnChatRefresh.Text = "Refresh";
            this.btnChatRefresh.UseVisualStyleBackColor = false;
            this.btnChatRefresh.Click += new System.EventHandler(this.btnChatRefresh_Click);
            // 
            // lblStatus
            // 
            this.lblStatus.Font = new System.Drawing.Font("Consolas", 7.5F);
            this.lblStatus.ForeColor = System.Drawing.Color.Gray;
            this.lblStatus.Location = new System.Drawing.Point(12, 448);
            this.lblStatus.Name = "lblStatus";
            this.lblStatus.Size = new System.Drawing.Size(460, 44);
            this.lblStatus.TabIndex = 3;
            this.lblStatus.Text = "Status: initializing...";
            // 
            // Form1
            // 
            this.AutoScaleDimensions = new System.Drawing.SizeF(8F, 16F);
            this.AutoScaleMode = System.Windows.Forms.AutoScaleMode.Font;
            this.BackColor = System.Drawing.Color.White;
            this.ClientSize = new System.Drawing.Size(484, 502);
            this.Controls.Add(this.lblStatus);
            this.Controls.Add(this.tabAuth);
            this.Controls.Add(this.lblSub);
            this.Controls.Add(this.lblTitle);
            this.FormBorderStyle = System.Windows.Forms.FormBorderStyle.FixedSingle;
            this.MaximizeBox = false;
            this.Name = "Form1";
            this.StartPosition = System.Windows.Forms.FormStartPosition.CenterScreen;
            this.Text = "ELLEN AUTH — raff2 v2.5";
            this.Load += new System.EventHandler(this.Form1_Load);
            this.tabAuth.ResumeLayout(false);
            this.tabAuthPage.ResumeLayout(false);
            this.tabAuthPage.PerformLayout();
            this.tabDashboard.ResumeLayout(false);
            this.tabDashboard.PerformLayout();
            this.tabVars.ResumeLayout(false);
            this.tabVars.PerformLayout();
            this.tabChat.ResumeLayout(false);
            this.tabChat.PerformLayout();
            this.ResumeLayout(false);
            this.PerformLayout();

        }

        #endregion
    }
}
