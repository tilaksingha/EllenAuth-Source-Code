/*
 * RAFF AUTH — Java SDK (rewritten, KeyAuth-style)
 * Spec: new RaffAuth(name, ownerid, secret, version, apiUrl)
 * Targets: desktop exe (jpackage), library JAR, Spring web
 */
package com.raffauth;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.security.MessageDigest;
import java.time.Duration;
import com.google.gson.*;
public class RaffAuth {
    private final String name, ownerid, secret, version, apiUrl;
    private final HttpClient http; private final Gson gson=new Gson();
    private String sessionToken; boolean inited=false;
    public static class RaffAuthException extends Exception { public RaffAuthException(String m){super(m);} }
    public RaffAuth(String name,String ownerid,String secret,String version,String apiUrl){
        this.name=name; this.ownerid=ownerid; this.secret=secret; this.version=version!=null?version:"1.0"; this.apiUrl=apiUrl!=null?apiUrl.replaceAll("/$",""):"http://localhost:8000";
        this.http=HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(10)).build();
    }
    public RaffAuth(String name,String ownerid,String secret){ this(name,ownerid,secret,"1.0","http://localhost:8000"); }
    public static String getHWID(){
        try{ String raw=System.getProperty("user.name")+System.getProperty("os.name")+Runtime.getRuntime().availableProcessors();
            MessageDigest md=MessageDigest.getInstance("SHA-256"); byte[] h=md.digest(raw.getBytes()); StringBuilder sb=new StringBuilder(); for(int i=0;i<16;i++) sb.append(String.format("%02x",h[i])); return sb.toString(); }catch(Exception e){ return "unknown-hwid"; }
    }
    private JsonObject post(String ep, JsonObject p) throws Exception{
        String url=apiUrl+ep; HttpRequest.Builder b=HttpRequest.newBuilder().uri(URI.create(url)).header("Content-Type","application/json").timeout(Duration.ofSeconds(10)).POST(HttpRequest.BodyPublishers.ofString(gson.toJson(p)));
        if(secret!=null&&!secret.isEmpty()) b.header("X-App-Secret",secret);
        if(ownerid!=null&&!ownerid.isEmpty()) b.header("X-Owner-Id",ownerid);
        HttpResponse<String> r=http.send(b.build(), HttpResponse.BodyHandlers.ofString());
        JsonObject j; try{ j=JsonParser.parseString(r.body()).getAsJsonObject(); }catch(Exception e){ throw new RaffAuthException("Invalid JSON: "+r.body()); }
        if(r.statusCode()>=400){ String m=j.has("detail")?j.get("detail").getAsString():j.has("message")?j.get("message").getAsString():r.body(); throw new RaffAuthException(m); }
        return j;
    }
    public boolean init() throws RaffAuthException{
        try{ JsonObject p=new JsonObject(); p.addProperty("version",version); p.addProperty("secret",secret);
            JsonObject r=post("/api/v1/"+name+"/init",p); if(r.has("success")&&r.get("success").getAsBoolean()){ inited=true; return true; } throw new RaffAuthException(r.has("message")?r.get("message").getAsString():"Init failed");
        }catch(RaffAuthException e){ throw e; }catch(Exception e){ throw new RaffAuthException("Init net: "+e.getMessage()); }
    }
    public JsonObject license(String key) throws RaffAuthException { return license(key,getHWID()); }
    public JsonObject license(String key,String hwid) throws RaffAuthException{
        try{ JsonObject p=new JsonObject(); p.addProperty("key",key); p.addProperty("hwid",hwid); p.addProperty("version",version);
            JsonObject r=post("/api/v1/"+name+"/license",p); if(r.has("success")&&r.get("success").getAsBoolean()){ if(r.has("session_token")) sessionToken=r.get("session_token").getAsString(); return r; } throw new RaffAuthException(r.has("message")?r.get("message").getAsString():"License failed");
        }catch(RaffAuthException e){ throw e; }catch(Exception e){ throw new RaffAuthException("License: "+e.getMessage()); }
    }
    public String var(String varId) throws RaffAuthException{
        try{ JsonObject p=new JsonObject(); p.addProperty("var_id",varId); if(sessionToken!=null) p.addProperty("session_token",sessionToken);
            JsonObject r=post("/api/v1/"+name+"/var",p); if(r.has("success")&&r.get("success").getAsBoolean()) return r.getAsJsonObject("data").get("value").getAsString(); throw new RaffAuthException(r.has("message")?r.get("message").getAsString():"Var failed");
        }catch(RaffAuthException e){ throw e; }catch(Exception e){ throw new RaffAuthException("Var: "+e.getMessage()); }
    }
    public boolean validate(){ if(sessionToken==null) return false; try{ JsonObject p=new JsonObject(); p.addProperty("session_token",sessionToken); JsonObject r=post("/api/v1/"+name+"/session/validate",p); return r.has("success")&&r.get("success").getAsBoolean(); }catch(Exception e){ return false; } }
    public String getSessionToken(){ return sessionToken; }
}
