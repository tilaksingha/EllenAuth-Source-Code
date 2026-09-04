/*
 * RAFF AUTH - C++ Client SDK (Header-only)
 * Supports: Windows EXE, DLL
 * Dependencies: cURL + nlohmann/json (or WinHTTP)
 * Build: g++ -lcurl example.cpp -o auth_example
 * 
 * Minimal version using WinHTTP for Windows without external deps alternative below.
 * This header uses libcurl for portability.
 */

#pragma once
#include <string>
#include <stdexcept>
#include <curl/curl.h>
#include <nlohmann/json.hpp>

namespace RaffAuth {

class RaffAuthError : public std::runtime_error {
public:
    explicit RaffAuthError(const std::string& msg) : std::runtime_error(msg) {}
};

class RaffAuth {
private:
    std::string appName;
    std::string secret;
    std::string version;
    std::string apiUrl;
    std::string sessionToken;
    bool initialized = false;

    static size_t WriteCallback(void* contents, size_t size, size_t nmemb, std::string* s) {
        s->append((char*)contents, size * nmemb);
        return size * nmemb;
    }

    std::string post(const std::string& endpoint, const nlohmann::json& payload) {
        CURL* curl = curl_easy_init();
        if (!curl) throw RaffAuthError("curl init failed");
        std::string url = apiUrl + endpoint;
        std::string response;
        std::string payloadStr = payload.dump();

        struct curl_slist* headers = nullptr;
        headers = curl_slist_append(headers, "Content-Type: application/json");
        if (!secret.empty()) {
            std::string hs = "X-App-Secret: " + secret;
            headers = curl_slist_append(headers, hs.c_str());
        }

        curl_easy_setopt(curl, CURLOPT_URL, url.c_str());
        curl_easy_setopt(curl, CURLOPT_POSTFIELDS, payloadStr.c_str());
        curl_easy_setopt(curl, CURLOPT_HTTPHEADER, headers);
        curl_easy_setopt(curl, CURLOPT_WRITEFUNCTION, WriteCallback);
        curl_easy_setopt(curl, CURLOPT_WRITEDATA, &response);
        curl_easy_setopt(curl, CURLOPT_TIMEOUT, 10L);

        CURLcode res = curl_easy_perform(curl);
        long code = 0;
        curl_easy_getinfo(curl, CURLINFO_RESPONSE_CODE, &code);
        curl_slist_free_all(headers);
        curl_easy_cleanup(curl);

        if (res != CURLE_OK) throw RaffAuthError(std::string("Network error: ") + curl_easy_strerror(res));
        if (code >= 400) {
            try {
                auto j = nlohmann::json::parse(response);
                std::string msg = j.contains("detail") ? j["detail"].get<std::string>() : j.contains("message") ? j["message"].get<std::string>() : response;
                throw RaffAuthError(msg);
            } catch (nlohmann::json::exception&) {
                throw RaffAuthError("HTTP " + std::to_string(code) + ": " + response);
            }
        }
        return response;
    }

public:
    RaffAuth(const std::string& appName_, const std::string& secret_, const std::string& version_ = "1.0", const std::string& apiUrl_ = "http://localhost:8000")
        : appName(appName_), secret(secret_), version(version_), apiUrl(apiUrl_) {
        // strip trailing slash
        if (!apiUrl.empty() && apiUrl.back() == '/') apiUrl.pop_back();
    }

    static std::string GetHWID() {
        // Simple HWID: use computer name + username hash
        // For production, use WMI: Win32_Processor + Win32_DiskDrive
        char buf[256] = {0};
        #ifdef _WIN32
        DWORD sz = sizeof(buf);
        GetComputerNameA(buf, &sz);
        #else
        gethostname(buf, sizeof(buf));
        #endif
        std::string raw = std::string(buf) + std::to_string(std::hash<std::string>{}(buf));
        // Simple hash to 32 hex
        unsigned char hash[32] = {0};
        for (size_t i = 0; i < raw.size(); ++i) hash[i % 32] ^= raw[i];
        char out[33] = {0};
        for (int i = 0; i < 16; ++i) sprintf(out + i*2, "%02x", hash[i]);
        return std::string(out);
    }

    bool init() {
        nlohmann::json payload = {{"version", version}, {"secret", secret}};
        std::string resp = post("/api/v1/" + appName + "/init", payload);
        auto j = nlohmann::json::parse(resp);
        if (j["success"].get<bool>()) { initialized = true; return true; }
        throw RaffAuthError(j["message"].get<std::string>());
    }

    nlohmann::json license(const std::string& key, const std::string& hwid = "") {
        std::string hw = hwid.empty() ? GetHWID() : hwid;
        nlohmann::json payload = {{"key", key}, {"hwid", hw}, {"version", version}};
        std::string resp = post("/api/v1/" + appName + "/license", payload);
        auto j = nlohmann::json::parse(resp);
        if (j["success"].get<bool>()) {
            sessionToken = j["session_token"].get<std::string>();
            return j;
        }
        throw RaffAuthError(j["message"].get<std::string>());
    }

    nlohmann::json login(const std::string& username, const std::string& password, const std::string& hwid = "") {
        std::string hw = hwid.empty() ? GetHWID() : hwid;
        nlohmann::json payload = {{"username", username}, {"password", password}, {"hwid", hw}};
        std::string resp = post("/api/v1/" + appName + "/login", payload);
        auto j = nlohmann::json::parse(resp);
        if (j["success"].get<bool>()) { sessionToken = j["session_token"].get<std::string>(); return j; }
        throw RaffAuthError(j["message"].get<std::string>());
    }

    std::string var(const std::string& varId) {
        nlohmann::json payload = {{"var_id", varId}, {"session_token", sessionToken}};
        std::string resp = post("/api/v1/" + appName + "/var", payload);
        auto j = nlohmann::json::parse(resp);
        if (j["success"].get<bool>()) return j["data"]["value"].get<std::string>();
        throw RaffAuthError(j["message"].get<std::string>());
    }

    bool validateSession() {
        if (sessionToken.empty()) return false;
        nlohmann::json payload = {{"session_token", sessionToken}};
        try {
            std::string resp = post("/api/v1/" + appName + "/session/validate", payload);
            auto j = nlohmann::json::parse(resp);
            return j["success"].get<bool>();
        } catch (...) { return false; }
    }

    std::string getSessionToken() const { return sessionToken; }
};

} // namespace RaffAuth
