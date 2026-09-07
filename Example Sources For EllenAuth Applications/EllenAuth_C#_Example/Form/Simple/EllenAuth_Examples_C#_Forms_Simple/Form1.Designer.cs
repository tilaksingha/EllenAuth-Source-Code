namespace EllenAuth_Examples_C__Forms_Simple
{
    partial class Form1
    {
        /// <summary>
        /// Required designer variable.
        /// </summary>
        private System.ComponentModel.IContainer components = null;

        private System.Windows.Forms.Label lblTitle;
        private System.Windows.Forms.Label lblSub;
        private System.Windows.Forms.Label lblKey;
        private System.Windows.Forms.TextBox txtKey;
        private System.Windows.Forms.Button btnLogin;
        private System.Windows.Forms.Label lblStatus;
        private System.Windows.Forms.Label lblHwid;
        private System.Windows.Forms.TextBox txtHwid;
        private System.Windows.Forms.Label lblInfo;
        private System.Windows.Forms.GroupBox gbRegister;
        private System.Windows.Forms.Label lblUsername;
        private System.Windows.Forms.TextBox txtUsername;
        private System.Windows.Forms.Label lblPassword;
        private System.Windows.Forms.TextBox txtPassword;
        private System.Windows.Forms.Label lblSubReg;
        private System.Windows.Forms.TextBox txtSubscription;
        private System.Windows.Forms.Button btnRegister;
        private System.Windows.Forms.Button btnUserLogin;

        /// <summary>
        /// Clean up any resources being used.
        /// </summary>
        /// <param name="disposing">true if managed resources should be disposed; otherwise, false.</param>
        protected override void Dispose(bool disposing)
        {
            if (disposing && (components != null))
            {
                components.Dispose();
            }
            base.Dispose(disposing);
        }

        #region Windows Form Designer generated code

        /// <summary>
        /// Required method for Designer support - do not modify
        /// the contents of this method with the code editor.
        /// </summary>
        private void InitializeComponent()
        {
            this.lblTitle = new System.Windows.Forms.Label();
            this.lblSub = new System.Windows.Forms.Label();
            this.lblKey = new System.Windows.Forms.Label();
            this.txtKey = new System.Windows.Forms.TextBox();
            this.btnLogin = new System.Windows.Forms.Button();
            this.lblStatus = new System.Windows.Forms.Label();
            this.lblHwid = new System.Windows.Forms.Label();
            this.txtHwid = new System.Windows.Forms.TextBox();
            this.lblInfo = new System.Windows.Forms.Label();
            this.gbRegister = new System.Windows.Forms.GroupBox();
            this.lblUsername = new System.Windows.Forms.Label();
            this.txtUsername = new System.Windows.Forms.TextBox();
            this.lblPassword = new System.Windows.Forms.Label();
            this.txtPassword = new System.Windows.Forms.TextBox();
            this.lblSubReg = new System.Windows.Forms.Label();
            this.txtSubscription = new System.Windows.Forms.TextBox();
            this.btnRegister = new System.Windows.Forms.Button();
            this.btnUserLogin = new System.Windows.Forms.Button();
            this.gbRegister.SuspendLayout();
            this.SuspendLayout();
            // 
            // lblTitle
            // 
            this.lblTitle.AutoSize = true;
            this.lblTitle.Font = new System.Drawing.Font("Segoe UI", 14F, System.Drawing.FontStyle.Bold);
            this.lblTitle.ForeColor = System.Drawing.Color.FromArgb(((int)(((byte)(106)))), ((int)(((byte)(13)))), ((int)(((byte)(173)))));
            this.lblTitle.Location = new System.Drawing.Point(18, 14);
            this.lblTitle.Name = "lblTitle";
            this.lblTitle.Size = new System.Drawing.Size(271, 32);
            this.lblTitle.TabIndex = 0;
            this.lblTitle.Text = "ELLEN AUTH — Simple";
            // 
            // lblSub
            // 
            this.lblSub.AutoSize = true;
            this.lblSub.Font = new System.Drawing.Font("Segoe UI", 7.5F);
            this.lblSub.ForeColor = System.Drawing.Color.Gray;
            this.lblSub.Location = new System.Drawing.Point(20, 44);
            this.lblSub.Name = "lblSub";
            this.lblSub.Size = new System.Drawing.Size(380, 17);
            this.lblSub.TabIndex = 1;
            this.lblSub.Text = "raff2 v2.5  •  owner TOUPPMTMC6  •  hardcoded  •  init on load";
            // 
            // lblKey
            // 
            this.lblKey.AutoSize = true;
            this.lblKey.Font = new System.Drawing.Font("Segoe UI", 9F, System.Drawing.FontStyle.Bold);
            this.lblKey.Location = new System.Drawing.Point(20, 108);
            this.lblKey.Name = "lblKey";
            this.lblKey.Size = new System.Drawing.Size(90, 20);
            this.lblKey.TabIndex = 4;
            this.lblKey.Text = "License Key";
            // 
            // txtKey
            // 
            this.txtKey.Font = new System.Drawing.Font("Consolas", 10F, System.Drawing.FontStyle.Bold);
            this.txtKey.Location = new System.Drawing.Point(22, 132);
            this.txtKey.Name = "txtKey";
            this.txtKey.Size = new System.Drawing.Size(318, 27);
            this.txtKey.TabIndex = 5;
            this.txtKey.Text = "RAFF-XXXX-XXXX-XXXX-XXXX";
            // 
            // btnLogin
            // 
            this.btnLogin.BackColor = System.Drawing.Color.FromArgb(((int)(((byte)(106)))), ((int)(((byte)(13)))), ((int)(((byte)(173)))));
            this.btnLogin.FlatAppearance.BorderSize = 0;
            this.btnLogin.FlatStyle = System.Windows.Forms.FlatStyle.Flat;
            this.btnLogin.Font = new System.Drawing.Font("Segoe UI", 9F, System.Drawing.FontStyle.Bold);
            this.btnLogin.ForeColor = System.Drawing.Color.White;
            this.btnLogin.Location = new System.Drawing.Point(348, 132);
            this.btnLogin.Name = "btnLogin";
            this.btnLogin.Size = new System.Drawing.Size(78, 27);
            this.btnLogin.TabIndex = 6;
            this.btnLogin.Text = "Login";
            this.btnLogin.UseVisualStyleBackColor = false;
            this.btnLogin.Click += new System.EventHandler(this.btnLogin_Click);
            // 
            // lblStatus
            // 
            this.lblStatus.Font = new System.Drawing.Font("Segoe UI", 8F, System.Drawing.FontStyle.Bold);
            this.lblStatus.ForeColor = System.Drawing.Color.Gray;
            this.lblStatus.Location = new System.Drawing.Point(20, 172);
            this.lblStatus.Name = "lblStatus";
            this.lblStatus.Size = new System.Drawing.Size(406, 38);
            this.lblStatus.TabIndex = 7;
            this.lblStatus.Text = "Status: initializing...";
            // 
            // lblHwid
            // 
            this.lblHwid.AutoSize = true;
            this.lblHwid.Font = new System.Drawing.Font("Segoe UI", 7F);
            this.lblHwid.ForeColor = System.Drawing.Color.Gray;
            this.lblHwid.Location = new System.Drawing.Point(20, 72);
            this.lblHwid.Name = "lblHwid";
            this.lblHwid.Size = new System.Drawing.Size(38, 15);
            this.lblHwid.TabIndex = 2;
            this.lblHwid.Text = "HWID";
            // 
            // txtHwid
            // 
            this.txtHwid.BackColor = System.Drawing.Color.FromArgb(((int)(((byte)(245)))), ((int)(((byte)(245)))), ((int)(((byte)(245)))));
            this.txtHwid.Font = new System.Drawing.Font("Consolas", 7F);
            this.txtHwid.Location = new System.Drawing.Point(62, 70);
            this.txtHwid.Name = "txtHwid";
            this.txtHwid.ReadOnly = true;
            this.txtHwid.Size = new System.Drawing.Size(364, 21);
            this.txtHwid.TabIndex = 3;
            this.txtHwid.TabStop = false;
            // 
            // lblInfo
            // 
            this.lblInfo.AutoSize = true;
            this.lblInfo.Font = new System.Drawing.Font("Segoe UI", 6.5F);
            this.lblInfo.ForeColor = System.Drawing.Color.Gray;
            this.lblInfo.Location = new System.Drawing.Point(20, 437);
            this.lblInfo.Name = "lblInfo";
            this.lblInfo.Size = new System.Drawing.Size(494, 13);
            this.lblInfo.TabIndex = 9;
            this.lblInfo.Text = "App: raff2  •  Version: 2.5  •  API: http://localhost:8000  •  Change in Form1.cs" +
    "  •  Sub: default lvl1";
            // 
            // gbRegister
            // 
            this.gbRegister.Controls.Add(this.lblUsername);
            this.gbRegister.Controls.Add(this.txtUsername);
            this.gbRegister.Controls.Add(this.lblPassword);
            this.gbRegister.Controls.Add(this.txtPassword);
            this.gbRegister.Controls.Add(this.lblSubReg);
            this.gbRegister.Controls.Add(this.txtSubscription);
            this.gbRegister.Controls.Add(this.btnRegister);
            this.gbRegister.Controls.Add(this.btnUserLogin);
            this.gbRegister.Font = new System.Drawing.Font("Segoe UI", 8F, System.Drawing.FontStyle.Bold);
            this.gbRegister.Location = new System.Drawing.Point(20, 210);
            this.gbRegister.Name = "gbRegister";
            this.gbRegister.Size = new System.Drawing.Size(461, 192);
            this.gbRegister.TabIndex = 8;
            this.gbRegister.TabStop = false;
            this.gbRegister.Text = "Register / Login — 3 fields username/password/key (hwid_lock true, sub optional d" +
    "efault)";
            // 
            // lblUsername
            // 
            this.lblUsername.AutoSize = true;
            this.lblUsername.Font = new System.Drawing.Font("Segoe UI", 7F);
            this.lblUsername.Location = new System.Drawing.Point(12, 59);
            this.lblUsername.Name = "lblUsername";
            this.lblUsername.Size = new System.Drawing.Size(60, 15);
            this.lblUsername.TabIndex = 0;
            this.lblUsername.Text = "Username";
            // 
            // txtUsername
            // 
            this.txtUsername.Font = new System.Drawing.Font("Consolas", 8F);
            this.txtUsername.Location = new System.Drawing.Point(12, 75);
            this.txtUsername.Name = "txtUsername";
            this.txtUsername.Size = new System.Drawing.Size(118, 23);
            this.txtUsername.TabIndex = 1;
            this.txtUsername.Text = "testuser1";
            // 
            // lblPassword
            // 
            this.lblPassword.AutoSize = true;
            this.lblPassword.Font = new System.Drawing.Font("Segoe UI", 7F);
            this.lblPassword.Location = new System.Drawing.Point(140, 59);
            this.lblPassword.Name = "lblPassword";
            this.lblPassword.Size = new System.Drawing.Size(57, 15);
            this.lblPassword.TabIndex = 2;
            this.lblPassword.Text = "Password";
            // 
            // txtPassword
            // 
            this.txtPassword.Font = new System.Drawing.Font("Consolas", 8F);
            this.txtPassword.Location = new System.Drawing.Point(140, 75);
            this.txtPassword.Name = "txtPassword";
            this.txtPassword.Size = new System.Drawing.Size(118, 23);
            this.txtPassword.TabIndex = 2;
            this.txtPassword.Text = "pass1234";
            this.txtPassword.UseSystemPasswordChar = true;
            // 
            // lblSubReg
            // 
            this.lblSubReg.AutoSize = true;
            this.lblSubReg.Font = new System.Drawing.Font("Segoe UI", 7F);
            this.lblSubReg.Location = new System.Drawing.Point(268, 59);
            this.lblSubReg.Name = "lblSubReg";
            this.lblSubReg.Size = new System.Drawing.Size(73, 15);
            this.lblSubReg.TabIndex = 3;
            this.lblSubReg.Text = "Subscription";
            // 
            // txtSubscription
            // 
            this.txtSubscription.Font = new System.Drawing.Font("Consolas", 8F);
            this.txtSubscription.Location = new System.Drawing.Point(268, 75);
            this.txtSubscription.Name = "txtSubscription";
            this.txtSubscription.Size = new System.Drawing.Size(124, 23);
            this.txtSubscription.TabIndex = 3;
            this.txtSubscription.Text = "default";
            // 
            // btnRegister
            // 
            this.btnRegister.BackColor = System.Drawing.Color.FromArgb(((int)(((byte)(52)))), ((int)(((byte)(152)))), ((int)(((byte)(219)))));
            this.btnRegister.FlatAppearance.BorderSize = 0;
            this.btnRegister.FlatStyle = System.Windows.Forms.FlatStyle.Flat;
            this.btnRegister.Font = new System.Drawing.Font("Segoe UI", 8F, System.Drawing.FontStyle.Bold);
            this.btnRegister.ForeColor = System.Drawing.Color.White;
            this.btnRegister.Location = new System.Drawing.Point(140, 107);
            this.btnRegister.Name = "btnRegister";
            this.btnRegister.Size = new System.Drawing.Size(118, 24);
            this.btnRegister.TabIndex = 4;
            this.btnRegister.Text = "Register (key)";
            this.btnRegister.UseVisualStyleBackColor = false;
            this.btnRegister.Click += new System.EventHandler(this.btnRegister_Click);
            // 
            // btnUserLogin
            // 
            this.btnUserLogin.BackColor = System.Drawing.Color.FromArgb(((int)(((byte)(0)))), ((int)(((byte)(128)))), ((int)(((byte)(0)))));
            this.btnUserLogin.FlatAppearance.BorderSize = 0;
            this.btnUserLogin.FlatStyle = System.Windows.Forms.FlatStyle.Flat;
            this.btnUserLogin.Font = new System.Drawing.Font("Segoe UI", 8F, System.Drawing.FontStyle.Bold);
            this.btnUserLogin.ForeColor = System.Drawing.Color.White;
            this.btnUserLogin.Location = new System.Drawing.Point(268, 107);
            this.btnUserLogin.Name = "btnUserLogin";
            this.btnUserLogin.Size = new System.Drawing.Size(124, 24);
            this.btnUserLogin.TabIndex = 5;
            this.btnUserLogin.Text = "Login (user)";
            this.btnUserLogin.UseVisualStyleBackColor = false;
            this.btnUserLogin.Click += new System.EventHandler(this.btnUserLogin_Click);
            // 
            // Form1
            // 
            this.AutoScaleDimensions = new System.Drawing.SizeF(8F, 16F);
            this.AutoScaleMode = System.Windows.Forms.AutoScaleMode.Font;
            this.BackColor = System.Drawing.Color.White;
            this.ClientSize = new System.Drawing.Size(528, 459);
            this.Controls.Add(this.lblInfo);
            this.Controls.Add(this.gbRegister);
            this.Controls.Add(this.lblStatus);
            this.Controls.Add(this.btnLogin);
            this.Controls.Add(this.txtKey);
            this.Controls.Add(this.lblKey);
            this.Controls.Add(this.txtHwid);
            this.Controls.Add(this.lblHwid);
            this.Controls.Add(this.lblSub);
            this.Controls.Add(this.lblTitle);
            this.FormBorderStyle = System.Windows.Forms.FormBorderStyle.FixedSingle;
            this.MaximizeBox = false;
            this.Name = "Form1";
            this.StartPosition = System.Windows.Forms.FormStartPosition.CenterScreen;
            this.Text = "ELLEN AUTH — Simple — raff2 v2.5 — Users+Subs";
            this.Load += new System.EventHandler(this.Form1_Load);
            this.gbRegister.ResumeLayout(false);
            this.gbRegister.PerformLayout();
            this.ResumeLayout(false);
            this.PerformLayout();

        }

        #endregion
    }
}
