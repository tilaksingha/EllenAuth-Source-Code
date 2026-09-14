import NextAuth from "next-auth";
import GithubProvider from "next-auth/providers/github";
import DiscordProvider from "next-auth/providers/discord";
import GoogleProvider from "next-auth/providers/google";

const RAFF_API = process.env.RAFF_API || process.env.NEXT_PUBLIC_RAFF_API || "http://localhost:8000";

const handler = NextAuth({
  providers: [
    GithubProvider({ clientId: process.env.GITHUB_ID || "", clientSecret: process.env.GITHUB_SECRET || "" }),
    DiscordProvider({ clientId: process.env.DISCORD_CLIENT_ID || "", clientSecret: process.env.DISCORD_CLIENT_SECRET || "" }),
    GoogleProvider({ clientId: process.env.GOOGLE_CLIENT_ID || "", clientSecret: process.env.GOOGLE_CLIENT_SECRET || "" }),
  ],
  callbacks: {
    async signIn({ user, account, profile }) {
      const email = user.email?.toLowerCase();
      if (!email) return false;
      try {
        // Check if web client already exists
        const check = await fetch(`/api/web/me`, {
          headers: { Authorization: `Bearer dummy` },
        }).catch(() => null);
        // Try to create via signup with OAuth-generated security code if not exists
        // We attempt a lightweight check: try to signin via web API with a dummy? Instead, just ensure client exists via direct Mongo check through API
        // For now, call /api/web/signup with OAuth data if client not found
        // We use a deterministic security code for OAuth users: OAUTH_<provider>_<id>
        const secCode = `OAUTH-${account?.provider}-${(user as any).id || email.slice(0,4)}`.toUpperCase().replace(/[^A-Z0-9_-]/g, "").slice(0,12);
        // Try to fetch existing client via signin with a random password? Not possible.
        // Instead, we directly ensure via API: POST /api/web/oauth-ensure (we will add this endpoint)
        await fetch(`/api/web/oauth-ensure`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            email,
            provider: account?.provider,
            provider_id: (user as any).id || email,
            name: user.name,
            security_code: secCode,
          }),
        }).catch(() => {});
      } catch (e) {
        console.error("OAuth ensure failed", e);
      }
      return true;
    },
    async session({ session, token }) {
      // @ts-ignore
      session.user.id = token.sub;
      // @ts-ignore
      session.user.email = token.email;
      return session;
    },
    async jwt({ token, user, account }) {
      if (user) {
        // @ts-ignore
        token.email = user.email;
      }
      return token;
    },
  },
  secret: process.env.NEXTAUTH_SECRET,
  pages: {
    signIn: "/signin",
  },
});

export { handler as GET, handler as POST };
