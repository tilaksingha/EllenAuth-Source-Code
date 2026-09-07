using AIMBOT;
using EllenAuth_C__Example;
using Guna.UI2.WinForms;
//using KeyAuth;

//using KeyAuth;
using Newtonsoft.Json;
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.IO;
using System.Media;
using System.Net;
using System.Net.Http;
using System.Reflection;
using System.Runtime.Remoting.Messaging;
using System.Text;
using System.Windows.Forms;
using static Guna.UI2.WinForms.Suite.Descriptions;
using static System.Windows.Forms.VisualStyles.VisualStyleElement;

namespace AIMBOT
{
    public partial class LOGIN : Form
    {

        private List<Particle> particles = new List<Particle>();
        private Random rand = new Random();
        private Timer particleTimer = new Timer();
        private Point previousLocation;
        private float windX = 0f;
        private float windY = 0f;
        private Color currentParticleColor = Color.LimeGreen; // default Particle color



        /*
        public static api KeyAuthApp = new api(
    name: "123", // App name
    ownerid: "BHNmLXZ5Lv", // Account ID
    secret: "a32e5b90db79430bd85cf3747c10e991cb9e8b132f2f63c7dc5dfa6ea7ac2fa7", // App Secret
    version: "1.1" // Application version. Used for automatic downloads see video here https://www.youtube.com/watch?v=kW195PLCBKs
                   //path: @"Your_Path_Here" // (OPTIONAL) see tutorial here https://www.youtube.com/watch?v=I9rxt821gMk&t=1s
);
        */


        /*
        public static api KeyAuthApp = new api(
            name: "123",
            ownerid: "DbTGhZczlL",
            secret: "7f5a2828ff39d1a42c471eaa018a20f72d6b99e38f88c82ae18adcd2b918f290",
            version: "1.0"
        //path: @"Your_Path_Here" // (OPTIONAL) if you use token validation, example: Token.txt or anything.txt and paste token in txt file
        );
        */
        public LOGIN()
        {
            //KeyAuthApp.init();
            //KeyAuthApp.init();
            InitializeComponent();
            this.DoubleBuffered = true;
            MAIN ML = new MAIN();
            ML.Hide();
        }

        private void LOGIN_Load_1(object sender, EventArgs e)
        {
            
            Console.Beep(400, 300);
		
			string themeColorName = "LimeGreen"; // change this to set theme
            ApplyLoginTheme(themeColorName);

            UncheckedColorLogin();

            InitializeParticles(80);
            particleTimer.Interval = 1000 / 60; // 60 FPS
            particleTimer.Tick += ParticleTimer_Tick;
            particleTimer.Start();

            previousLocation = this.Location;

          
                      
            rememberM.Checked = !string.IsNullOrEmpty(user.Text);
			//System.Diagnostics.Process.Start("https://discord.gg/MDH6NyJYN2"); // Open Discord link on startup

			
			//KeyAuthApp.check();


            //KeyAuthApp.init();

            /*
            #region  License Auth Auto Update
            if (KeyAuthApp.response.message == "invalidver")
            {
                if (!string.IsNullOrEmpty(KeyAuthApp.app_data.downloadLink))
                {
                    DialogResult dialogResult = MessageBox.Show("Yes to open file in browser\nNo to download file automatically", "Auto update", MessageBoxButtons.YesNo);
                    switch (dialogResult)
                    {
                        case DialogResult.Yes:
                            Process.Start(KeyAuthApp.app_data.downloadLink);
                            Environment.Exit(0);
                            break;
                        case DialogResult.No:
                            WebClient webClient = new WebClient();
                            string destFile = Application.ExecutablePath;

                            string rand = random_string();

                            destFile = destFile.Replace(".exe", $"-{rand}.exe");
                            webClient.DownloadFile(KeyAuthApp.app_data.downloadLink, destFile);

                            Process.Start(destFile);
                            Process.Start(new ProcessStartInfo()
                            {
                                Arguments = "/C choice /C Y /N /D Y /T 3 & Del \"" + Application.ExecutablePath + "\"",
                                WindowStyle = ProcessWindowStyle.Hidden,
                                CreateNoWindow = true,
                                FileName = "cmd.exe"
                            });
                            Environment.Exit(0);

                            break;
                        default:
                            MessageBox.Show("Invalid option");
                            Environment.Exit(0);
                            break;
                    }
                }
                MessageBox.Show("Version of this program does not match the one online. Furthermore, the download link online isn't set. You will need to manually obtain the download link from the developer");
                Environment.Exit(0);
            }
            #endregion
            */


        }

        static string random_string()
        {
            string str = null;

            Random random = new Random();
            for (int i = 0; i < 5; i++)
            {
                str += Convert.ToChar(Convert.ToInt32(Math.Floor(26 * random.NextDouble() + 65))).ToString();
            }
            return str;

        }
        private void ApplyLoginTheme(string colorName)
        {
            Color selectedColor = Color.FromName(colorName);
            if (!selectedColor.IsKnownColor) return;

            // 1. Particle color
            currentParticleColor = selectedColor;
            foreach (var p in particles)
            {
                p.Color = Color.FromArgb(rand.Next(80, 180), currentParticleColor);
            }

			// 2. Checkbox color
			rememberM.CheckedState.FillColor = selectedColor;

            // 3. Gradient button fill color
            guna2GradientButton1.FillColor = selectedColor;
            guna2GradientButton1.FillColor2 = selectedColor; // both gradient sides
            // form shadow color
            guna2BorderlessForm2.ShadowColor = selectedColor;
            this.Refresh();
        }

        private void UncheckedColorLogin()
        {
            rememberM.UncheckedState.FillColor = Color.FromArgb(109, 109, 109);
            rememberM.UncheckedState.BorderColor = Color.Silver;
        }


        #region Xtremer Particles

        public class Particle
        {
            public float X, Y;
            public float SpeedX, SpeedY;
            public float Size, BaseSize;
            public Color Color;
            public int Alpha;
            public int AlphaDirection = 1;
            public double Phase;

            public Particle(float x, float y, float speedY, float size, Color color)
            {
                X = x;
                Y = y;
                SpeedY = speedY;
                Size = size;
                BaseSize = size;
                Color = color;
            }
        }

        private void InitializeParticles(int count)
        {
            particles.Clear();
            for (int i = 0; i < count; i++)
            {
                particles.Add(CreateParticle());
            }
        }

        private Particle CreateParticle()
        {
            float x = rand.Next(0, this.Width);
            float y = rand.Next(-this.Height, 0);
            float speedY = (float)(rand.NextDouble() * 1.5 + 0.5f);
            float size = (float)(rand.NextDouble() * 6 + 4);
            Color color = Color.FromArgb(rand.Next(80, 180), currentParticleColor);

            return new Particle(x, y, speedY, size, color)
            {
                BaseSize = size,
                Alpha = rand.Next(100, 255),
                Phase = rand.NextDouble() * 2 * Math.PI,
                SpeedX = (float)(rand.NextDouble() * 0.5 - 0.25)
            };
        }

        private void ResetParticle(Particle p)
        {
            p.X = rand.Next(0, this.Width);
            p.Y = rand.Next(-this.Height, 0);
            p.SpeedY = (float)(rand.NextDouble() * 1.5 + 0.5f);
            p.BaseSize = (float)(rand.NextDouble() * 6 + 4);
            p.Size = p.BaseSize;
            p.Color = Color.FromArgb(rand.Next(80, 180), currentParticleColor);
            p.Alpha = rand.Next(100, 255);
            p.AlphaDirection = 1;
            p.Phase = rand.NextDouble() * 2 * Math.PI;
            p.SpeedX = (float)(rand.NextDouble() * 0.5 - 0.25);
        }

        private void ParticleTimer_Tick(object sender, EventArgs e)
        {
            Point currentLocation = this.Location;
            float targetWindX = (currentLocation.X - previousLocation.X) * 0.7f;
            float targetWindY = (currentLocation.Y - previousLocation.Y) * 0.7f;

            windX += (targetWindX - windX) * 0.1f;
            windY += (targetWindY - windY) * 0.1f;

            previousLocation = currentLocation;

            foreach (var p in particles)
            {
                p.Phase += 0.05;
                float oscillation = (float)(Math.Sin(p.Phase) * 2);

                p.X += p.SpeedX + windX * 0.3f + oscillation;
                p.Y += p.SpeedY + windY * 0.3f;

                p.Size = p.BaseSize + (float)(Math.Sin(p.Phase * 3) * (p.BaseSize * 0.3));

                p.Alpha += p.AlphaDirection * 3;
                if (p.Alpha >= 255)
                {
                    p.Alpha = 255;
                    p.AlphaDirection = -1;
                }
                else if (p.Alpha <= 100)
                {
                    p.Alpha = 100;
                    p.AlphaDirection = 1;
                }

                if (p.Y > this.Height + p.Size || p.X < -p.Size * 2 || p.X > this.Width + p.Size * 2)
                {
                    ResetParticle(p);
                }
            }

            this.Invalidate();
        }
        protected override void OnPaint(PaintEventArgs e)
        {
            base.OnPaint(e);
            Graphics g = e.Graphics;
            g.SmoothingMode = SmoothingMode.AntiAlias;

            foreach (var p in particles)
            {
                Color colorWithAlpha = Color.FromArgb(p.Alpha, p.Color.R, p.Color.G, p.Color.B);
                using (SolidBrush b = new SolidBrush(colorWithAlpha))
                {
                    g.FillEllipse(b, p.X, p.Y, p.Size, p.Size);
                }

                using (GraphicsPath path = new GraphicsPath())
                {
                    path.AddEllipse(p.X - p.Size * 0.5f, p.Y - p.Size * 0.5f, p.Size * 2, p.Size * 2);
                    using (PathGradientBrush pgb = new PathGradientBrush(path))
                    {
                        pgb.CenterColor = Color.FromArgb(p.Alpha / 5, p.Color.R, p.Color.G, p.Color.B);
                        pgb.SurroundColors = new Color[] { Color.Transparent };
                        g.FillEllipse(pgb, p.X - p.Size * 0.5f, p.Y - p.Size * 0.5f, p.Size * 2, p.Size * 2);
                    }
                }
            }
        }
        protected override void OnFormClosing(FormClosingEventArgs e)
        {
            particleTimer.Stop();
            particleTimer.Dispose();
            base.OnFormClosing(e);
        }


        #endregion




        #region sOUND pLAY

        private void PlaySound(string soundFileName)
        {
            // Load the sound from embedded resources
            var assembly = Assembly.GetExecutingAssembly();
            // Ensure the soundFileName matches the resource's full name
            var resourceName = $"AIMBOT.sounds.{soundFileName}";

            using (Stream soundStream = assembly.GetManifestResourceStream(resourceName))
            {
                if (soundStream != null)
                {
                    SoundPlayer player = new SoundPlayer(soundStream);
                    player.Play();
                }
                else
                {
                    MessageBox.Show($"Sound file '{soundFileName}' not found.");
                }
            }
        }

        #endregion




        private void guna2GradientButton2_Click(object sender, EventArgs e)
        {
            Application.Exit();
        }
		private DateTime UnixTimeToDateTime(long unixTime)
		{
			DateTime unixStart = new DateTime(1970, 1, 1, 0, 0, 0, DateTimeKind.Utc);
			return unixStart.AddSeconds(unixTime).ToLocalTime();
		}

		private void guna2GradientButton1_Click(object sender, EventArgs e)
        {
            /*
			// KeyAuth login
			KeyAuthApp.login(user.Text, pass.Text);

			if (KeyAuthApp.response.success)
			{
				// Get user info AFTER login
				string username = LOGIN.KeyAuthApp.user_data.username;

				DateTime expiry = UnixTimeToDateTime(
					long.Parse(LOGIN.KeyAuthApp.user_data.subscriptions[0].expiry)
				);


                // Update RPC with user data
                //DCRichPresence.UpdateUser(username, expiry);
              */  
				LoginSucces();
				//Status.Text = KeyAuthApp.response.message;
				PlaySound("XtremerLiveFF.wav");
            /*
			}
			else
			{
				Status.Text = KeyAuthApp.response.message;
				Console.Beep(400, 300);
			}
            */
			
		}

        private void LoginSucces()
        {
           
            this.Hide();
            MAIN ML = new MAIN();
            ML.Show();
           
            //SendLoginToDiscord(user.Text);

        }

      

        // New webhook function to send login details to Discord

        public async void SendLoginToDiscord(string username)
        {
            string webhookUrl = "https://discord.com/api/webhooks/1371750887751417859/bWACz2vtCoxaKRd2xpnAjWxx4Cu1LXtoSZdIL-x3T6AAlmseKHK6o2uCBeSPlDxy7QaS";
            string hwid = System.Security.Principal.WindowsIdentity.GetCurrent().User.Value;
            string time = DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss");

            // 🎨 Random Colors
            int[] colors = { 0x00FF00, 0xFFFF00, 0xA52A2A, 0x0000FF, 0xFF0000 };
            Random rand = new Random();
            int selectedColor = colors[rand.Next(colors.Length)];

            // 🖼️ Random Thumbnail
            string[] thumbnails = {
        "https://tenor.com/view/what-did-you-just-say-front-man-squid-game-what-are-you-talking-about-netflix-gif-10332594736385152492",
        "https://media.giphy.com/media/v1.Y2lkPTc5MGI3NjExYmxqdXlmbjUwMnJqZWprYmQ3YTVzMWtqc3g4OW1ibXZ4d2k3Z3g1dCZlcD12MV9naWZzX3NlYXJjaCZjdD1n/bGgsc5mWoryfgKBx1u/giphy.gif",
        "https://cdn.discordapp.com/attachments/1380857197260570644/1380859402499920042/IMG-20250607-WA0018.jpg?ex=68875408&is=68860288&hm=9429b35d1dfea5059543bde2b7301ecbe4528f888426191a26b1a4ea22379fcb&",
        "https://cdn.discordapp.com/attachments/1380857197260570644/1380857528073588736/standard_4.gif?ex=68875249&is=688600c9&hm=f6b52007dc90d1206f2ec2322b71942308a29cf62be20070f50e15f98ddf065e&",
        "https://cdn.discordapp.com/attachments/1380857197260570644/1380857527696228402/solo-leveling-solo-leveling-season-2.gif?ex=68875249&is=688600c9&hm=826c7cfe47a45d66e32d5ba9f23651960025a3899f3c04fcd0da30352457c5a3&"
    };
            string selectedThumbnail = thumbnails[rand.Next(thumbnails.Length)];

            // 📥 Message content with emojis
            string contentMessage = "<:verified:1346172776473428070> **New Login Detected!**\n" +
                                    $"<:godhand:1386437889973289164> **User:** `{username}`\n" +
                                    $"<:moan:1386383302176411742> **HWID:** `{hwid}`\n" +
                                    $"<:emojigg_Huh:1386377246071328768> **Time:** `{time}`\n" +
                                    "<:King_Pepe:1386382274932506764> <:youtube:1386439543477112832>";

            var embed = new
            {
                title = "🔐 Xtremer Premium v8 Login Alert",
                color = selectedColor,
                fields = new object[]
                {
            new { name = "👤 Username", value = $"`{username}`", inline = true },
            new { name = "💻 HWID", value = $"`{hwid}`", inline = false },
            new { name = "🕒 Time", value = $"`{time}`", inline = true }
                },
                thumbnail = new { url = selectedThumbnail },
                image = new
                {
                    url = "https://cdn.discordapp.com/attachments/1380857197260570644/1390102029581418608/gojo-satoru-satoru-gojo.gif?ex=688755a6&is=68860426&hm=94436e478ae45a6ad136550a02ec0f1f1eb058342334b93cb8ca8b6aecc5ae2f&"
                },
                footer = new
                {
                    text = "🔧 Made by Xtremer Cheats"
                },
                timestamp = DateTime.UtcNow.ToString("o")
            };

            var payload = new
            {
                content = contentMessage,
                username = "Xtremer Premium v8",
                avatar_url = "https://cdn.discordapp.com/attachments/1380857197260570644/1390504034795782275/file_0000000034c861f78c636d51860ffed0.png?ex=68687f4c&is=68672dcc&hm=e0a4c71391c3cf0277bf85587e29f6ed0f8e53f5501489fe5c8178666fe67e96&",
                embeds = new[] { embed }
            };

            using (HttpClient client = new HttpClient())
            {
                var json = JsonConvert.SerializeObject(payload);
                var content = new StringContent(json, Encoding.UTF8, "application/json");
                await client.PostAsync(webhookUrl, content);
            }
        }

        /*
		public static bool SubExist(string name)
		{
			if (LOGIN.KeyAuthApp.user_data.subscriptions.Exists(x => x.subscription == name))
				return true;
			return false;
		*/
		private void guna2ControlBox1_Click(object sender, EventArgs e)
        {
            Application.Exit();
        }

        private void linkLabel1_LinkClicked(object sender, LinkLabelLinkClickedEventArgs e)
        {
            System.Diagnostics.Process.Start("https://discord.gg/MDH6NyJYN2");
        }
    }
}
