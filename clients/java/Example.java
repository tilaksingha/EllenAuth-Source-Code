import com.raffauth.RaffAuth;
import com.google.gson.JsonObject;

public class Example {
    public static void main(String[] args) {
        RaffAuth auth = new RaffAuth("MyApp", "your_secret_here", "1.0", "http://localhost:8000");
        try {
            auth.init();
            System.out.println("[+] Initialized");
        } catch (RaffAuth.RaffAuthException e) {
            System.err.println("[-] Init failed: " + e.getMessage());
            return;
        }
        try {
            JsonObject res = auth.license("RAFF-XXXX-XXXX-XXXX-XXXX");
            System.out.println("[+] License valid: " + res);
            System.out.println("    Session: " + auth.getSessionToken().substring(0,16) + "...");
            System.out.println("    Valid: " + auth.validateSession());
            // String invite = auth.var("discord_invite");
        } catch (RaffAuth.RaffAuthException e) {
            System.err.println("[-] Auth failed: " + e.getMessage());
            System.exit(1);
        }
        System.out.println("[+] Access granted");
    }
}
// JAR usage: add raffauth.jar to classpath
// Web (Spring): @Service class AuthService { RaffAuth auth = new RaffAuth(...); boolean check(String key){ try{auth.license(key); return auth.validateSession();}catch(Exception e){return false;}} }
