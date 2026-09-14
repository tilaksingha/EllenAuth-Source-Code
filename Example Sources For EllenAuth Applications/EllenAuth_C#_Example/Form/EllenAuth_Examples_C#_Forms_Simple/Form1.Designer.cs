namespace EllenAuth_Examples_C__Forms_Simple
{
    partial class Form1
    {
        private System.ComponentModel.IContainer components = null;

        private System.Windows.Forms.Label lblTitle;
        private System.Windows.Forms.Label lblSub;
        private System.Windows.Forms.TabControl tabAuth;
        private System.Windows.Forms.TabPage tabLogin;
        private System.Windows.Forms.TabPage tabRegister;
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
            this.tabLogin = new System.Windows.Forms.TabPage();
            this.lblUsernameLogin = new System.Windows.Forms.Label();
            this.txtUsernameLogin = new System.Windows.Forms.TextBox();
            this.lblPasswordLogin = new System.Windows.Forms.Label();
            this.txtPasswordLogin = new System.Windows.Forms.TextBox();
            this.btnLogin = new System.Windows.Forms.Button();
            this.tabRegister = new System.Windows.Forms.TabPage();
            this.lblUsernameReg = new System.Windows.Forms.Label();
            this.txtUsernameReg = new System.Windows.Forms.TextBox();
            this.lblPasswordReg = new System.Windows.Forms.Label();
            this.txtPasswordReg = new System.Windows.Forms.TextBox();
            this.lblKeyReg = new System.Windows.Forms.Label();
            this.txtKeyReg = new System.Windows.Forms.TextBox();
            this.btnRegister = new System.Windows.Forms.Button();
            this.lblStatus = new System.Windows.Forms.Label();
            this.tabAuth.SuspendLayout();
            this.tabLogin.SuspendLayout();
            this.tabRegister.SuspendLayout();
            this.SuspendLayout();
            // 
            // lblTitle
            // 
            this.lblTitle.AutoSize = true;
            this.lblTitle.Font = new System.Drawing.Font("Segoe UI", 14F, System.Drawing.FontStyle.Bold);
            this.lblTitle.ForeColor = System.Drawing.Color.FromArgb(((int)(((byte)(106)))), ((int)(((byte)(13)))), ((int)(((byte)(173)))));
            this.lblTitle.Location = new System.Drawing.Point(14, 10);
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
            this.lblSub.Location = new System.Drawing.Point(17, 40);
            this.lblSub.Name = "lblSub";
            this.lblSub.Size = new System.Drawing.Size(201, 17);
            this.lblSub.TabIndex = 1;
            this.lblSub.Text = "auth •  hardcoded  •  init on load";
            // 
            // tabAuth
            // 
            this.tabAuth.Controls.Add(this.tabLogin);
            this.tabAuth.Controls.Add(this.tabRegister);
            this.tabAuth.Font = new System.Drawing.Font("Segoe UI", 8F, System.Drawing.FontStyle.Bold);
            this.tabAuth.Location = new System.Drawing.Point(16, 68);
            this.tabAuth.Name = "tabAuth";
            this.tabAuth.SelectedIndex = 0;
            this.tabAuth.Size = new System.Drawing.Size(368, 210);
            this.tabAuth.TabIndex = 2;
            // 
            // tabLogin
            // 
            this.tabLogin.BackColor = System.Drawing.Color.White;
            this.tabLogin.Controls.Add(this.lblUsernameLogin);
            this.tabLogin.Controls.Add(this.txtUsernameLogin);
            this.tabLogin.Controls.Add(this.lblPasswordLogin);
            this.tabLogin.Controls.Add(this.txtPasswordLogin);
            this.tabLogin.Controls.Add(this.btnLogin);
            this.tabLogin.Location = new System.Drawing.Point(4, 26);
            this.tabLogin.Name = "tabLogin";
            this.tabLogin.Padding = new System.Windows.Forms.Padding(10);
            this.tabLogin.Size = new System.Drawing.Size(360, 180);
            this.tabLogin.TabIndex = 0;
            this.tabLogin.Text = "Login";
            // 
            // lblUsernameLogin
            // 
            this.lblUsernameLogin.AutoSize = true;
            this.lblUsernameLogin.Font = new System.Drawing.Font("Segoe UI", 7.5F);
            this.lblUsernameLogin.Location = new System.Drawing.Point(12, 14);
            this.lblUsernameLogin.Name = "lblUsernameLogin";
            this.lblUsernameLogin.Size = new System.Drawing.Size(67, 17);
            this.lblUsernameLogin.TabIndex = 0;
            this.lblUsernameLogin.Text = "Username";
            // 
            // txtUsernameLogin
            // 
            this.txtUsernameLogin.Font = new System.Drawing.Font("Consolas", 9F);
            this.txtUsernameLogin.Location = new System.Drawing.Point(14, 32);
            this.txtUsernameLogin.Name = "txtUsernameLogin";
            this.txtUsernameLogin.Size = new System.Drawing.Size(330, 25);
            this.txtUsernameLogin.TabIndex = 1;
            this.txtUsernameLogin.Text = "testuser1";
            // 
            // lblPasswordLogin
            // 
            this.lblPasswordLogin.AutoSize = true;
            this.lblPasswordLogin.Font = new System.Drawing.Font("Segoe UI", 7.5F);
            this.lblPasswordLogin.Location = new System.Drawing.Point(12, 68);
            this.lblPasswordLogin.Name = "lblPasswordLogin";
            this.lblPasswordLogin.Size = new System.Drawing.Size(64, 17);
            this.lblPasswordLogin.TabIndex = 2;
            this.lblPasswordLogin.Text = "Password";
            // 
            // txtPasswordLogin
            // 
            this.txtPasswordLogin.Font = new System.Drawing.Font("Consolas", 9F);
            this.txtPasswordLogin.Location = new System.Drawing.Point(14, 86);
            this.txtPasswordLogin.Name = "txtPasswordLogin";
            this.txtPasswordLogin.Size = new System.Drawing.Size(330, 25);
            this.txtPasswordLogin.TabIndex = 2;
            this.txtPasswordLogin.Text = "pass1234";
            this.txtPasswordLogin.UseSystemPasswordChar = true;
            // 
            // btnLogin
            // 
            this.btnLogin.BackColor = System.Drawing.Color.FromArgb(((int)(((byte)(0)))), ((int)(((byte)(128)))), ((int)(((byte)(0)))));
            this.btnLogin.FlatAppearance.BorderSize = 0;
            this.btnLogin.FlatStyle = System.Windows.Forms.FlatStyle.Flat;
            this.btnLogin.Font = new System.Drawing.Font("Segoe UI", 9F, System.Drawing.FontStyle.Bold);
            this.btnLogin.ForeColor = System.Drawing.Color.White;
            this.btnLogin.Location = new System.Drawing.Point(14, 128);
            this.btnLogin.Name = "btnLogin";
            this.btnLogin.Size = new System.Drawing.Size(330, 34);
            this.btnLogin.TabIndex = 3;
            this.btnLogin.Text = "Login";
            this.btnLogin.UseVisualStyleBackColor = false;
            this.btnLogin.Click += new System.EventHandler(this.btnLogin_Click);
            // 
            // tabRegister
            // 
            this.tabRegister.BackColor = System.Drawing.Color.White;
            this.tabRegister.Controls.Add(this.lblUsernameReg);
            this.tabRegister.Controls.Add(this.txtUsernameReg);
            this.tabRegister.Controls.Add(this.lblPasswordReg);
            this.tabRegister.Controls.Add(this.txtPasswordReg);
            this.tabRegister.Controls.Add(this.lblKeyReg);
            this.tabRegister.Controls.Add(this.txtKeyReg);
            this.tabRegister.Controls.Add(this.btnRegister);
            this.tabRegister.Location = new System.Drawing.Point(4, 26);
            this.tabRegister.Name = "tabRegister";
            this.tabRegister.Padding = new System.Windows.Forms.Padding(10);
            this.tabRegister.Size = new System.Drawing.Size(360, 180);
            this.tabRegister.TabIndex = 1;
            this.tabRegister.Text = "Register";
            // 
            // lblUsernameReg
            // 
            this.lblUsernameReg.AutoSize = true;
            this.lblUsernameReg.Font = new System.Drawing.Font("Segoe UI", 7.5F);
            this.lblUsernameReg.Location = new System.Drawing.Point(12, 10);
            this.lblUsernameReg.Name = "lblUsernameReg";
            this.lblUsernameReg.Size = new System.Drawing.Size(67, 17);
            this.lblUsernameReg.TabIndex = 0;
            this.lblUsernameReg.Text = "Username";
            // 
            // txtUsernameReg
            // 
            this.txtUsernameReg.Font = new System.Drawing.Font("Consolas", 9F);
            this.txtUsernameReg.Location = new System.Drawing.Point(14, 28);
            this.txtUsernameReg.Name = "txtUsernameReg";
            this.txtUsernameReg.Size = new System.Drawing.Size(155, 25);
            this.txtUsernameReg.TabIndex = 0;
            this.txtUsernameReg.Text = "testuser1";
            // 
            // lblPasswordReg
            // 
            this.lblPasswordReg.AutoSize = true;
            this.lblPasswordReg.Font = new System.Drawing.Font("Segoe UI", 7.5F);
            this.lblPasswordReg.Location = new System.Drawing.Point(186, 10);
            this.lblPasswordReg.Name = "lblPasswordReg";
            this.lblPasswordReg.Size = new System.Drawing.Size(64, 17);
            this.lblPasswordReg.TabIndex = 2;
            this.lblPasswordReg.Text = "Password";
            // 
            // txtPasswordReg
            // 
            this.txtPasswordReg.Font = new System.Drawing.Font("Consolas", 9F);
            this.txtPasswordReg.Location = new System.Drawing.Point(188, 28);
            this.txtPasswordReg.Name = "txtPasswordReg";
            this.txtPasswordReg.Size = new System.Drawing.Size(156, 25);
            this.txtPasswordReg.TabIndex = 1;
            this.txtPasswordReg.Text = "pass1234";
            this.txtPasswordReg.UseSystemPasswordChar = true;
            // 
            // lblKeyReg
            // 
            this.lblKeyReg.AutoSize = true;
            this.lblKeyReg.Font = new System.Drawing.Font("Segoe UI", 7.5F);
            this.lblKeyReg.Location = new System.Drawing.Point(12, 64);
            this.lblKeyReg.Name = "lblKeyReg";
            this.lblKeyReg.Size = new System.Drawing.Size(129, 17);
            this.lblKeyReg.TabIndex = 4;
            this.lblKeyReg.Text = "License Key (RAFF-...)";
            // 
            // txtKeyReg
            // 
            this.txtKeyReg.Font = new System.Drawing.Font("Consolas", 8F, System.Drawing.FontStyle.Bold);
            this.txtKeyReg.Location = new System.Drawing.Point(14, 82);
            this.txtKeyReg.Name = "txtKeyReg";
            this.txtKeyReg.Size = new System.Drawing.Size(330, 23);
            this.txtKeyReg.TabIndex = 2;
            this.txtKeyReg.Text = "RAFF-XXXX-XXXX-XXXX-XXXX";
            // 
            // btnRegister
            // 
            this.btnRegister.BackColor = System.Drawing.Color.FromArgb(((int)(((byte)(52)))), ((int)(((byte)(152)))), ((int)(((byte)(219)))));
            this.btnRegister.FlatAppearance.BorderSize = 0;
            this.btnRegister.FlatStyle = System.Windows.Forms.FlatStyle.Flat;
            this.btnRegister.Font = new System.Drawing.Font("Segoe UI", 9F, System.Drawing.FontStyle.Bold);
            this.btnRegister.ForeColor = System.Drawing.Color.White;
            this.btnRegister.Location = new System.Drawing.Point(14, 122);
            this.btnRegister.Name = "btnRegister";
            this.btnRegister.Size = new System.Drawing.Size(330, 34);
            this.btnRegister.TabIndex = 3;
            this.btnRegister.Text = "Register";
            this.btnRegister.UseVisualStyleBackColor = false;
            this.btnRegister.Click += new System.EventHandler(this.btnRegister_Click);
            // 
            // lblStatus
            // 
            this.lblStatus.Font = new System.Drawing.Font("Consolas", 7.5F);
            this.lblStatus.ForeColor = System.Drawing.Color.Gray;
            this.lblStatus.Location = new System.Drawing.Point(16, 288);
            this.lblStatus.Name = "lblStatus";
            this.lblStatus.Size = new System.Drawing.Size(368, 48);
            this.lblStatus.TabIndex = 3;
            this.lblStatus.Text = "Status: initializing...";
            // 
            // Form1
            // 
            this.AutoScaleDimensions = new System.Drawing.SizeF(8F, 16F);
            this.AutoScaleMode = System.Windows.Forms.AutoScaleMode.Font;
            this.BackColor = System.Drawing.Color.White;
            this.ClientSize = new System.Drawing.Size(400, 350);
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
            this.tabLogin.ResumeLayout(false);
            this.tabLogin.PerformLayout();
            this.tabRegister.ResumeLayout(false);
            this.tabRegister.PerformLayout();
            this.ResumeLayout(false);
            this.PerformLayout();

        }

        #endregion
    }
}
