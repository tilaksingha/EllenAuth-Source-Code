/*
 * RAFF AUTH — Java SDK (EllenAuth core, universal)
 * Spec: new RaffAuth(name, ownerid, secret, version, apiUrl)
 * Targets: desktop exe (jpackage), library JAR/DLL (Class Library), Spring web (localhost/website), APK (Android)
 * DLL-safe: stateless HTTP, no file DB, no EntryAssembly, no HttpListener
 * APK: HWID falls back to ANDROID_ID hash when Windows SID not available — pass explicit hwid via register/login overload if needed
 */
package com.raffauth;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.security.MessageDigest;
import java.time.Duration;
import java.util.Base64;
import com.google.gson.*;
public class RaffAuth {
    private final String name, ownerid, secret, version, apiUrl;
    private final HttpClient http; private final Gson gson=new Gson();
    private String sessionToken; boolean inited=false;
    public String responseMessage; public boolean responseSuccess;
    public static class RaffAuthException extends Exception { public RaffAuthException(String m){super(m);} }
    public RaffAuth(String name,String ownerid,String secret,String version,String apiUrl){
        this.name=name; this.ownerid=ownerid; this.secret=secret; this.version=version!=null?version:"1.0"; this.apiUrl=apiUrl!=null?apiUrl.replaceAll("/$",""):"http://localhost:8000";
        this.http=HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(10)).build();
    }
    public RaffAuth(String name,String ownerid,String secret){ this(name,ownerid,secret,"1.0","http://localhost:8000"); }
    public static String getHWID(){
        // WindowsIdentity SID parity: on Windows would be S-1-5-21-..., but Java fallback hash is stateless and DLL-safe
        // For APK, caller can override: auth.register(..., androidId)
        try{ String raw=System.getProperty("user.name")+System.getProperty("os.name")+Runtime.getRuntime().availableProcessors()+System.getProperty("user.home");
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
    public void checkInit() throws RaffAuthException { if(!inited) throw new RaffAuthException("Call init() first"); }
    public String expirydaysleft(String type,int idx){ try{ checkInit();}catch(Exception e){} return "0"; }
    public boolean init() throws RaffAuthException{
        try{ JsonObject p=new JsonObject(); p.addProperty("version",version); p.addProperty("secret",secret); p.addProperty("ownerid",ownerid); p.addProperty("hash",""); p.addProperty("enckey","");
            JsonObject r=post("/api/v1/"+name+"/init",p); if(r.has("success")&&r.get("success").getAsBoolean()){ inited=true; responseSuccess=true; responseMessage="Initialized"; return true; } throw new RaffAuthException(r.has("message")?r.get("message").getAsString():"Init failed");
        }catch(RaffAuthException e){ responseSuccess=false; responseMessage=e.getMessage(); throw e; }catch(Exception e){ responseSuccess=false; responseMessage=e.getMessage(); throw new RaffAuthException("Init net: "+e.getMessage()); }
    }
    public void initSync() throws RaffAuthException { init(); }
    public JsonObject license(String key) throws RaffAuthException { return license(key,getHWID()); }
    public JsonObject license(String key,String hwid) throws RaffAuthException{
        try{ JsonObject p=new JsonObject(); p.addProperty("key",key); p.addProperty("hwid",hwid); p.addProperty("version",version); p.addProperty("ownerid",ownerid);
            JsonObject r=post("/api/v1/"+name+"/license",p); if(r.has("success")&&r.get("success").getAsBoolean()){ if(r.has("session_token")) sessionToken=r.get("session_token").getAsString(); else if(r.has("sessionToken")) sessionToken=r.get("sessionToken").getAsString(); responseSuccess=true; responseMessage="License ok"; return r; } throw new RaffAuthException(r.has("message")?r.get("message").getAsString():r.has("detail")?r.get("detail").getAsString():"License failed");
        }catch(RaffAuthException e){ responseSuccess=false; responseMessage=e.getMessage(); throw e; }catch(Exception e){ responseSuccess=false; responseMessage=e.getMessage(); throw new RaffAuthException("License: "+e.getMessage()); }
    }
    // KeyAuth 3-field register/login
    public JsonObject register(String username,String password,String key) throws RaffAuthException { return register(username,password,key,getHWID()); }
    public JsonObject register(String username,String password,String key,String hwid) throws RaffAuthException{
        try{ checkInit(); JsonObject p=new JsonObject(); p.addProperty("username",username); p.addProperty("pass",password); p.addProperty("key",key); p.addProperty("hwid",hwid); p.addProperty("ownerid",ownerid);
            JsonObject r=post("/api/v1/"+name+"/register",p); if(r.has("success")&&r.get("success").getAsBoolean()){ if(r.has("session_token")) sessionToken=r.get("session_token").getAsString(); responseSuccess=true; return r;} throw new RaffAuthException(r.has("message")?r.get("message").getAsString():"Register failed");
        }catch(RaffAuthException e){ responseSuccess=false; responseMessage=e.getMessage(); throw e; }catch(Exception e){ responseSuccess=false; responseMessage=e.getMessage(); throw new RaffAuthException("Register: "+e.getMessage());}
    }
    public JsonObject login(String username,String password) throws RaffAuthException { return login(username,password,getHWID()); }
    public JsonObject login(String username,String password,String hwid) throws RaffAuthException{
        try{ checkInit(); JsonObject p=new JsonObject(); p.addProperty("username",username); p.addProperty("pass",password); p.addProperty("hwid",hwid); p.addProperty("ownerid",ownerid);
            JsonObject r=post("/api/v1/"+name+"/login",p); if(r.has("success")&&r.get("success").getAsBoolean()){ if(r.has("session_token")) sessionToken=r.get("session_token").getAsString(); responseSuccess=true; return r;} throw new RaffAuthException(r.has("message")?r.get("message").getAsString():"Login failed");
        }catch(RaffAuthException e){ responseSuccess=false; responseMessage=e.getMessage(); throw e; }catch(Exception e){ responseSuccess=false; responseMessage=e.getMessage(); throw new RaffAuthException("Login: "+e.getMessage());}
    }
    public String var(String varId) throws RaffAuthException{
        try{ checkInit(); JsonObject p=new JsonObject(); p.addProperty("var_id",varId); if(sessionToken!=null) p.addProperty("session_token",sessionToken); p.addProperty("ownerid",ownerid);
            JsonObject r=post("/api/v1/"+name+"/var",p); if(r.has("success")&&r.get("success").getAsBoolean()) return r.getAsJsonObject("data").get("value").getAsString(); throw new RaffAuthException(r.has("message")?r.get("message").getAsString():"Var failed");
        }catch(RaffAuthException e){ throw e; }catch(Exception e){ throw new RaffAuthException("Var: "+e.getMessage()); }
    }
    public boolean setvar(String varId,String data) throws RaffAuthException{
        try{ checkInit(); if(sessionToken==null) throw new RaffAuthException("Not logged in");
            JsonObject p=new JsonObject(); p.addProperty("var",varId); p.addProperty("data",data); p.addProperty("session_token",sessionToken); p.addProperty("ownerid",ownerid);
            JsonObject r=post("/api/v1/"+name+"/setvar",p); return r.has("success")&&r.get("success").getAsBoolean();
        }catch(RaffAuthException e){ throw e; }catch(Exception e){ throw new RaffAuthException("setvar: "+e.getMessage()); }
    }
    public String getvar(String varId) throws RaffAuthException{
        try{ checkInit(); if(sessionToken==null) throw new RaffAuthException("Not logged in");
            JsonObject p=new JsonObject(); p.addProperty("var",varId); p.addProperty("session_token",sessionToken); p.addProperty("ownerid",ownerid);
            JsonObject r=post("/api/v1/"+name+"/getvar",p); if(r.has("success")&&r.get("success").getAsBoolean()){ if(r.has("response")) return r.get("response").getAsString(); return r.get("message").getAsString();} throw new RaffAuthException("getvar failed");
        }catch(RaffAuthException e){ throw e; }catch(Exception e){ throw new RaffAuthException("getvar: "+e.getMessage()); }
    }
    public void fetchStats() throws RaffAuthException{
        try{ checkInit(); JsonObject p=new JsonObject(); p.addProperty("ownerid",ownerid); p.addProperty("secret",secret);
            JsonObject r=post("/api/v1/"+name+"/fetchStats",p); if(!(r.has("success")&&r.get("success").getAsBoolean())) throw new RaffAuthException("fetchStats failed");
        }catch(RaffAuthException e){ throw e; }catch(Exception e){ throw new RaffAuthException("fetchStats: "+e.getMessage());}
    }
    public boolean validate(){ if(sessionToken==null) return false; try{ JsonObject p=new JsonObject(); p.addProperty("session_token",sessionToken); p.addProperty("ownerid",ownerid); JsonObject r=post("/api/v1/"+name+"/session/validate",p); return r.has("success")&&r.get("success").getAsBoolean(); }catch(Exception e){ return false; } }
    public void check() throws RaffAuthException { if(!validate()) throw new RaffAuthException("Session invalid"); }
    public boolean checkblack() throws RaffAuthException{
        try{ checkInit(); JsonObject p=new JsonObject(); p.addProperty("hwid",getHWID()); p.addProperty("ownerid",ownerid);
            JsonObject r=post("/api/v1/"+name+"/check-blacklist",p); if(r.has("data")&&r.getAsJsonObject("data").has("blacklisted")) return r.getAsJsonObject("data").get("blacklisted").getAsBoolean(); return !(r.has("success")&&r.get("success").getAsBoolean()); }catch(RaffAuthException e){throw e;}catch(Exception e){ throw new RaffAuthException("checkblack: "+e.getMessage());}
    }
    public void logout() throws RaffAuthException{
        try{ checkInit(); if(sessionToken==null) throw new RaffAuthException("No session"); JsonObject p=new JsonObject(); p.addProperty("session_token",sessionToken); p.addProperty("ownerid",ownerid);
            JsonObject r=post("/api/v1/"+name+"/logout",p); if(r.has("success")&&r.get("success").getAsBoolean()){ sessionToken=null; return;} throw new RaffAuthException("logout failed"); }catch(RaffAuthException e){throw e;}catch(Exception e){ throw new RaffAuthException("logout: "+e.getMessage());}
    }
    public void ban(String reason) throws RaffAuthException{
        try{ checkInit(); JsonObject p=new JsonObject(); p.addProperty("session_token",sessionToken); if(reason!=null) p.addProperty("reason",reason); p.addProperty("ownerid",ownerid);
            JsonObject r=post("/api/v1/"+name+"/ban",p); if(!(r.has("success")&&r.get("success").getAsBoolean())) throw new RaffAuthException("ban failed"); }catch(RaffAuthException e){throw e;}catch(Exception e){ throw new RaffAuthException("ban: "+e.getMessage());}
    }
    public void upgrade(String username,String key) throws RaffAuthException{
        try{ checkInit(); JsonObject p=new JsonObject(); p.addProperty("username",username); p.addProperty("key",key); p.addProperty("ownerid",ownerid);
            JsonObject r=post("/api/v1/"+name+"/upgrade",p); if(!(r.has("success")&&r.get("success").getAsBoolean())) throw new RaffAuthException("upgrade failed"); }catch(RaffAuthException e){throw e;}catch(Exception e){ throw new RaffAuthException("upgrade: "+e.getMessage());}
    }
    public void log(String msg) throws RaffAuthException{
        try{ checkInit(); JsonObject p=new JsonObject(); p.addProperty("message",msg); p.addProperty("pcuser",System.getProperty("user.name")); if(sessionToken!=null) p.addProperty("session_token",sessionToken); p.addProperty("ownerid",ownerid); post("/api/v1/"+name+"/log",p);}catch(RaffAuthException e){throw e;}catch(Exception e){ throw new RaffAuthException("log: "+e.getMessage());}
    }
    public String webhook(String webid,String param,String body,String conttype) throws RaffAuthException{
        try{ checkInit(); if(sessionToken==null) throw new RaffAuthException("Not logged in"); JsonObject p=new JsonObject(); p.addProperty("webid",webid); p.addProperty("param",param); p.addProperty("body",body); p.addProperty("conttype",conttype); p.addProperty("session_token",sessionToken); p.addProperty("ownerid",ownerid);
            JsonObject r=post("/api/v1/"+name+"/webhook",p); if(r.has("success")&&r.get("success").getAsBoolean()&&r.has("response")) return r.get("response").getAsString(); throw new RaffAuthException("webhook failed"); }catch(RaffAuthException e){throw e;}catch(Exception e){ throw new RaffAuthException("webhook: "+e.getMessage());}
    }
    public byte[] download(String fileid) throws RaffAuthException{
        try{ checkInit(); if(sessionToken==null) throw new RaffAuthException("Not logged in"); JsonObject p=new JsonObject(); p.addProperty("fileid",fileid); p.addProperty("session_token",sessionToken); p.addProperty("ownerid",ownerid);
            JsonObject r=post("/api/v1/"+name+"/file",p); if(r.has("success")&&r.get("success").getAsBoolean()&&r.has("contents")) return Base64.getDecoder().decode(r.get("contents").getAsString()); throw new RaffAuthException("download failed"); }catch(RaffAuthException e){throw e;}catch(Exception e){ throw new RaffAuthException("download: "+e.getMessage());}
    }
    public void changeUsername(String newUsername) throws RaffAuthException{
        try{ checkInit(); if(sessionToken==null) throw new RaffAuthException("Not logged in"); JsonObject p=new JsonObject(); p.addProperty("session_token",sessionToken); p.addProperty("newUsername",newUsername); p.addProperty("ownerid",ownerid);
            JsonObject r=post("/api/v1/"+name+"/changeUsername",p); if(!(r.has("success")&&r.get("success").getAsBoolean())) throw new RaffAuthException("changeUsername failed"); }catch(RaffAuthException e){throw e;}catch(Exception e){ throw new RaffAuthException("changeUsername: "+e.getMessage());}
    }
    public boolean chatsend(String message, String channel) throws RaffAuthException{
        try{ checkInit(); if(sessionToken==null) throw new RaffAuthException("Not logged in"); JsonObject p=new JsonObject(); p.addProperty("channel",channel); p.addProperty("message",message); p.addProperty("session_token",sessionToken); p.addProperty("ownerid",ownerid);
            JsonObject r=post("/api/v1/"+name+"/chatsend",p); if(r.has("success")&&r.get("success").getAsBoolean()) return true; throw new RaffAuthException("chatsend failed"); }catch(RaffAuthException e){throw e;}catch(Exception e){ throw new RaffAuthException("chatsend: "+e.getMessage());}
    }
    public com.google.gson.JsonArray chatget(String channel) throws RaffAuthException{
        try{ checkInit(); if(sessionToken==null) throw new RaffAuthException("Not logged in"); JsonObject p=new JsonObject(); p.addProperty("channel",channel); p.addProperty("session_token",sessionToken); p.addProperty("ownerid",ownerid);
            JsonObject r=post("/api/v1/"+name+"/chatget",p); if(r.has("success")&&r.get("success").getAsBoolean()&&r.has("messages")) return r.getAsJsonArray("messages"); throw new RaffAuthException("chatget failed"); }catch(RaffAuthException e){throw e;}catch(Exception e){ throw new RaffAuthException("chatget: "+e.getMessage());}
    }
    public String getSessionToken(){ return sessionToken; }
}
