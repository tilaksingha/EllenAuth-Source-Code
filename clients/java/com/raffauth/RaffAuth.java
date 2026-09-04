/*
 * RAFF AUTH - Java Client SDK
 * Supports: Desktop (EXE via jpackage), Library (JAR), Web (Spring localhost)
 * Dependencies: com.google.code.gson:gson or org.json, Java 11+ HttpClient
 * Maven: <dependency><groupId>com.google.code.gson</groupId><artifactId>gson</artifactId><version>2.10.1</version></dependency>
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
    private final String appName;
    private final String secret;
    private final String version;
    private final String apiUrl;
    private final HttpClient http;
    private final Gson gson = new Gson();
    private String sessionToken;
    private boolean initialized = false;

    public static class RaffAuthException extends Exception {
        public RaffAuthException(String msg) { super(msg); }
    }

    public RaffAuth(String appName, String secret, String version, String apiUrl) {
        this.appName = appName;
        this.secret = secret;
        this.version = version != null ? version : "1.0";
        this.apiUrl = apiUrl != null ? apiUrl.replaceAll("/$", "") : "http://localhost:8000";
        this.http = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(10)).build();
    }

    public RaffAuth(String appName, String secret) {
        this(appName, secret, "1.0", "http://localhost:8000");
    }

    public static String getHWID() {
        try {
            String raw = System.getProperty("user.name") + System.getProperty("os.name") + System.getProperty("os.arch") + Runtime.getRuntime().availableProcessors();
            MessageDigest md = MessageDigest.getInstance("SHA-256");
            byte[] hash = md.digest(raw.getBytes());
            StringBuilder sb = new StringBuilder();
            for (int i = 0; i < 16; i++) sb.append(String.format("%02x", hash[i]));
            return sb.toString();
        } catch (Exception e) {
            return "unknown-hwid";
        }
    }

    private JsonObject post(String endpoint, JsonObject payload) throws Exception {
        String url = apiUrl + endpoint;
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create(url))
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(gson.toJson(payload)));
        if (secret != null && !secret.isEmpty()) builder.header("X-App-Secret", secret);
        HttpRequest req = builder.build();
        HttpResponse<String> res = http.send(req, HttpResponse.BodyHandlers.ofString());
        JsonObject json;
        try {
            json = JsonParser.parseString(res.body()).getAsJsonObject();
        } catch (Exception e) {
            throw new RaffAuthException("Invalid JSON: " + res.body());
        }
        if (res.statusCode() >= 400) {
            String msg = json.has("detail") ? json.get("detail").getAsString() : json.has("message") ? json.get("message").getAsString() : res.body();
            throw new RaffAuthException(msg);
        }
        return json;
    }

    public boolean init() throws RaffAuthException {
        try {
            JsonObject payload = new JsonObject();
            payload.addProperty("version", version);
            payload.addProperty("secret", secret);
            JsonObject res = post("/api/v1/" + appName + "/init", payload);
            if (res.has("success") && res.get("success").getAsBoolean()) {
                initialized = true;
                return true;
            }
            throw new RaffAuthException(res.has("message") ? res.get("message").getAsString() : "Init failed");
        } catch (RaffAuthException e) { throw e; }
        catch (Exception e) { throw new RaffAuthException("Init network error: " + e.getMessage()); }
    }

    public JsonObject license(String key) throws RaffAuthException {
        return license(key, getHWID());
    }

    public JsonObject license(String key, String hwid) throws RaffAuthException {
        try {
            JsonObject payload = new JsonObject();
            payload.addProperty("key", key);
            payload.addProperty("hwid", hwid);
            payload.addProperty("version", version);
            JsonObject res = post("/api/v1/" + appName + "/license", payload);
            if (res.has("success") && res.get("success").getAsBoolean()) {
                if (res.has("session_token")) sessionToken = res.get("session_token").getAsString();
                return res;
            }
            throw new RaffAuthException(res.has("message") ? res.get("message").getAsString() : "License failed");
        } catch (RaffAuthException e) { throw e; }
        catch (Exception e) { throw new RaffAuthException("License error: " + e.getMessage()); }
    }

    public JsonObject login(String username, String password) throws RaffAuthException {
        return login(username, password, getHWID());
    }

    public JsonObject login(String username, String password, String hwid) throws RaffAuthException {
        try {
            JsonObject payload = new JsonObject();
            payload.addProperty("username", username);
            payload.addProperty("password", password);
            payload.addProperty("hwid", hwid);
            JsonObject res = post("/api/v1/" + appName + "/login", payload);
            if (res.has("success") && res.get("success").getAsBoolean()) {
                if (res.has("session_token")) sessionToken = res.get("session_token").getAsString();
                return res;
            }
            throw new RaffAuthException(res.has("message") ? res.get("message").getAsString() : "Login failed");
        } catch (RaffAuthException e) { throw e; }
        catch (Exception e) { throw new RaffAuthException("Login error: " + e.getMessage()); }
    }

    public JsonObject register(String username, String password, String key) throws RaffAuthException {
        return register(username, password, key, getHWID());
    }

    public JsonObject register(String username, String password, String key, String hwid) throws RaffAuthException {
        try {
            JsonObject payload = new JsonObject();
            payload.addProperty("username", username);
            payload.addProperty("password", password);
            payload.addProperty("key", key);
            payload.addProperty("hwid", hwid);
            JsonObject res = post("/api/v1/" + appName + "/register", payload);
            if (res.has("success") && res.get("success").getAsBoolean()) {
                if (res.has("session_token")) sessionToken = res.get("session_token").getAsString();
                return res;
            }
            throw new RaffAuthException(res.has("message") ? res.get("message").getAsString() : "Register failed");
        } catch (RaffAuthException e) { throw e; }
        catch (Exception e) { throw new RaffAuthException("Register error: " + e.getMessage()); }
    }

    public String var(String varId) throws RaffAuthException {
        try {
            JsonObject payload = new JsonObject();
            payload.addProperty("var_id", varId);
            if (sessionToken != null) payload.addProperty("session_token", sessionToken);
            JsonObject res = post("/api/v1/" + appName + "/var", payload);
            if (res.has("success") && res.get("success").getAsBoolean()) {
                return res.getAsJsonObject("data").get("value").getAsString();
            }
            throw new RaffAuthException(res.has("message") ? res.get("message").getAsString() : "Var failed");
        } catch (RaffAuthException e) { throw e; }
        catch (Exception e) { throw new RaffAuthException("Var error: " + e.getMessage()); }
    }

    public boolean validateSession() {
        if (sessionToken == null) return false;
        try {
            JsonObject payload = new JsonObject();
            payload.addProperty("session_token", sessionToken);
            JsonObject res = post("/api/v1/" + appName + "/session/validate", payload);
            return res.has("success") && res.get("success").getAsBoolean();
        } catch (Exception e) { return false; }
    }

    public String getSessionToken() { return sessionToken; }
    public boolean isInitialized() { return initialized; }
}
