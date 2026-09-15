/*
 * RAFF AUTH — C++ SDK (EllenAuth core, universal, header-only)
 * Spec: RaffAuth(name, ownerid, secret, version, api_url)
 * Targets: EXE, DLL (Class Library/injected), Web (via http), APK (NDK)
 * DLL-safe: stateless HTTP, no file DB, no HttpListener, no EntryAssembly
 * Deps: libcurl + nlohmann/json
 * DLL usage: RaffAuth auth("raff2","TOUPPMTMC6","b288...","2.5"); auth.init(); auth.license() / auth.login() / auth.register()
 */
#pragma once
#include <string>
#include <stdexcept>
#include <curl/curl.h>
#include <nlohmann/json.hpp>
#ifdef _WIN32
#include <windows.h>
#include <securitybaseapi.h>
#endif

namespace RaffAuth {
class RaffAuthError : public std::runtime_error { public: explicit RaffAuthError(const std::string& m):std::runtime_error(m){} };
class RaffAuth {
private:
    std::string name, ownerid, secret, version, apiUrl, sessionToken; bool inited=false;
    static size_t WriteCb(void* c,size_t s,size_t n,std::string* out){ out->append((char*)c,s*n); return s*n; }
    std::string post(const std::string& ep,const nlohmann::json& payload){
        CURL* curl=curl_easy_init(); if(!curl) throw RaffAuthError("curl init");
        std::string url=apiUrl+ep, resp, ps=payload.dump();
        struct curl_slist* h=nullptr;
        h=curl_slist_append(h,"Content-Type: application/json");
        if(!secret.empty()){ std::string hs="X-App-Secret: "+secret; h=curl_slist_append(h,hs.c_str()); }
        if(!ownerid.empty()){ std::string ho="X-Owner-Id: "+ownerid; h=curl_slist_append(h,ho.c_str()); }
        curl_easy_setopt(curl,CURLOPT_URL,url.c_str());
        curl_easy_setopt(curl,CURLOPT_POSTFIELDS,ps.c_str());
        curl_easy_setopt(curl,CURLOPT_HTTPHEADER,h);
        curl_easy_setopt(curl,CURLOPT_WRITEFUNCTION,WriteCb);
        curl_easy_setopt(curl,CURLOPT_WRITEDATA,&resp);
        curl_easy_setopt(curl,CURLOPT_TIMEOUT,10L);
        curl_easy_setopt(curl,CURLOPT_PROXY,""); // Proxy=null like KeyAuth WebClient.Proxy=null -> DLL-safe
        CURLcode rc=curl_easy_perform(curl); long code=0; curl_easy_getinfo(curl,CURLINFO_RESPONSE_CODE,&code);
        curl_slist_free_all(h); curl_easy_cleanup(curl);
        if(rc!=CURLE_OK) throw RaffAuthError(std::string("Network: ")+curl_easy_strerror(rc));
        if(code>=400){
            try{ auto j=nlohmann::json::parse(resp); std::string m=j.contains("detail")?j["detail"].get<std::string>():j.contains("message")?j["message"].get<std::string>():resp; throw RaffAuthError(m);}catch(nlohmann::json::exception&){ throw RaffAuthError("HTTP "+std::to_string(code)+": "+resp); }
        }
        return resp;
    }
    void checkInit() const { if(!inited) throw RaffAuthError("Call init() first");}
public:
    RaffAuth(const std::string& n,const std::string& oid,const std::string& s,const std::string& v="1.0",const std::string& url="http://localhost:8000"):name(n),ownerid(oid),secret(s),version(v),apiUrl(url){ if(!apiUrl.empty()&&apiUrl.back()=='/') apiUrl.pop_back(); }
    static std::string GetHWID(){
        // Try Windows SID like C# GetHWID, fallback to hostname hash — DLL-safe: works in injected process
#ifdef _WIN32
        try {
            // Attempt to get SID via GetTokenInformation? Fallback to simple
            char buf[256]={0}; DWORD sz=sizeof(buf); GetComputerNameA(buf,&sz);
            std::string raw=std::string(buf)+std::to_string(std::hash<std::string>{}(buf));
            // Note: For injected DLL, this still resolves host-agnostic machine identifier (stateless)
            unsigned char h[32]={0}; for(size_t i=0;i<raw.size();++i) h[i%32]^=raw[i];
            char out[33]={0}; for(int i=0;i<16;++i) sprintf(out+i*2,"%02x",h[i]); return std::string(out);
        } catch(...){}
#endif
        char buf2[256]={0};
#ifndef _WIN32
        gethostname(buf2,sizeof(buf2));
#else
        DWORD sz2=sizeof(buf2); GetComputerNameA(buf2,&sz2);
#endif
        std::string raw=std::string(buf2)+std::to_string(std::hash<std::string>{}(std::string(buf2)));
        unsigned char h[32]={0}; for(size_t i=0;i<raw.size();++i) h[i%32]^=raw[i];
        char out[33]={0}; for(int i=0;i<16;++i) sprintf(out+i*2,"%02x",h[i]); return std::string(out);
    }
    bool init(){
        nlohmann::json p={{"version",version},{"secret",secret},{"ownerid",ownerid},{"hash",""},{"enckey",""}};
        auto r=post("/api/v1/"+name+"/init",p);
        auto j=nlohmann::json::parse(r); if(j["success"].get<bool>()){ inited=true; return true; } throw RaffAuthError(j.value("message","init failed"));
    }
    void initSync(){ init(); }
    nlohmann::json license(const std::string& key,const std::string& hwid=""){
        std::string hw=hwid.empty()?GetHWID():hwid;
        nlohmann::json p={{"key",key},{"hwid",hw},{"version",version},{"ownerid",ownerid}};
        auto r=post("/api/v1/"+name+"/license",p);
        auto j=nlohmann::json::parse(r); if(j["success"].get<bool>()){ sessionToken=j.value("session_token", j.value("sessionToken","")); return j; } throw RaffAuthError(j.value("message","license failed"));
    }
    nlohmann::json registerUser(const std::string& username,const std::string& password,const std::string& key,const std::string& hwid=""){
        checkInit(); std::string hw=hwid.empty()?GetHWID():hwid;
        nlohmann::json p={{"username",username},{"pass",password},{"key",key},{"hwid",hw},{"ownerid",ownerid}};
        auto r=post("/api/v1/"+name+"/register",p);
        auto j=nlohmann::json::parse(r); if(j["success"].get<bool>()){ sessionToken=j.value("session_token",""); return j; } throw RaffAuthError(j.value("message","register failed"));
    }
    nlohmann::json login(const std::string& username,const std::string& password,const std::string& hwid=""){
        checkInit(); std::string hw=hwid.empty()?GetHWID():hwid;
        nlohmann::json p={{"username",username},{"pass",password},{"hwid",hw},{"ownerid",ownerid}};
        auto r=post("/api/v1/"+name+"/login",p);
        auto j=nlohmann::json::parse(r); if(j["success"].get<bool>()){ sessionToken=j.value("session_token",""); return j; } throw RaffAuthError(j.value("message","login failed"));
    }
    // compat aliases like KeyAuth lowercase
    nlohmann::json register_(const std::string& u,const std::string& p,const std::string& k){ return registerUser(u,p,k); }
    std::string var(const std::string& vid){
        checkInit(); nlohmann::json p={{"var_id",vid},{"session_token",sessionToken},{"ownerid",ownerid}};
        auto r=post("/api/v1/"+name+"/var",p);
        auto j=nlohmann::json::parse(r); if(j["success"].get<bool>()) return j["data"]["value"].get<std::string>(); throw RaffAuthError(j.value("message","var failed"));
    }
    bool setvar(const std::string& varid, const std::string& data){
        checkInit(); if(sessionToken.empty()) throw RaffAuthError("Not logged in");
        nlohmann::json p={{"var",varid},{"data",data},{"session_token",sessionToken},{"ownerid",ownerid}};
        auto r=post("/api/v1/"+name+"/setvar",p); auto j=nlohmann::json::parse(r); return j["success"].get<bool>();
    }
    std::string getvar(const std::string& varid){
        checkInit(); if(sessionToken.empty()) throw RaffAuthError("Not logged in");
        nlohmann::json p={{"var",varid},{"session_token",sessionToken},{"ownerid",ownerid}};
        auto r=post("/api/v1/"+name+"/getvar",p); auto j=nlohmann::json::parse(r); if(j["success"].get<bool>()){ if(j.contains("response")) return j["response"].get<std::string>(); return j["message"].get<std::string>(); } throw RaffAuthError("getvar failed");
    }
    void fetchStats(){
        checkInit(); nlohmann::json p={{"ownerid",ownerid},{"secret",secret}};
        auto r=post("/api/v1/"+name+"/fetchStats",p); auto j=nlohmann::json::parse(r); if(!j["success"].get<bool>()) throw RaffAuthError("fetchStats failed");
    }
    bool validate(){
        if(sessionToken.empty()) return false;
        nlohmann::json p={{"session_token",sessionToken},{"ownerid",ownerid}};
        try{ auto r=post("/api/v1/"+name+"/session/validate",p); auto j=nlohmann::json::parse(r); return j["success"].get<bool>(); }catch(...){ return false; }
    }
    void check(){ if(!validate()) throw RaffAuthError("Session invalid"); }
    bool checkblack(){
        checkInit(); nlohmann::json p={{"hwid",GetHWID()},{"ownerid",ownerid}};
        auto r=post("/api/v1/"+name+"/check-blacklist",p); auto j=nlohmann::json::parse(r);
        if(j.contains("data") && j["data"].contains("blacklisted")) return j["data"]["blacklisted"].get<bool>();
        return !j["success"].get<bool>();
    }
    void logout(){
        checkInit(); if(sessionToken.empty()) throw RaffAuthError("No session");
        nlohmann::json p={{"session_token",sessionToken},{"ownerid",ownerid}};
        auto r=post("/api/v1/"+name+"/logout",p); auto j=nlohmann::json::parse(r); if(j["success"].get<bool>()){ sessionToken=""; return;} throw RaffAuthError("logout failed");
    }
    void ban(const std::string& reason=""){
        checkInit(); nlohmann::json p={{"session_token",sessionToken},{"reason",reason},{"ownerid",ownerid}};
        auto r=post("/api/v1/"+name+"/ban",p); auto j=nlohmann::json::parse(r); if(!j["success"].get<bool>()) throw RaffAuthError("ban failed");
    }
    void upgrade(const std::string& username,const std::string& key){
        checkInit(); nlohmann::json p={{"username",username},{"key",key},{"ownerid",ownerid}};
        auto r=post("/api/v1/"+name+"/upgrade",p); auto j=nlohmann::json::parse(r); if(!j["success"].get<bool>()) throw RaffAuthError("upgrade failed");
    }
    void log(const std::string& msg){
        checkInit(); nlohmann::json p={{"message",msg},{"pcuser","unknown"},{"session_token",sessionToken},{"ownerid",ownerid}};
        post("/api/v1/"+name+"/log",p);
    }
    std::string webhook(const std::string& webid,const std::string& param="",const std::string& body="",const std::string& conttype=""){
        checkInit(); if(sessionToken.empty()) throw RaffAuthError("Not logged in");
        nlohmann::json p={{"webid",webid},{"param",param},{"body",body},{"conttype",conttype},{"session_token",sessionToken},{"ownerid",ownerid}};
        auto r=post("/api/v1/"+name+"/webhook",p); auto j=nlohmann::json::parse(r); if(j["success"].get<bool>()) return j.value("response",""); throw RaffAuthError("webhook failed");
    }
    std::string download(const std::string& fileid){
        checkInit(); if(sessionToken.empty()) throw RaffAuthError("Not logged in");
        nlohmann::json p={{"fileid",fileid},{"session_token",sessionToken},{"ownerid",ownerid}};
        auto r=post("/api/v1/"+name+"/file",p); auto j=nlohmann::json::parse(r); if(j["success"].get<bool>() && j.contains("contents")) return j["contents"].get<std::string>(); throw RaffAuthError("download failed");
    }
    bool chatsend(const std::string& message, const std::string& channel="general"){
        checkInit(); if(sessionToken.empty()) throw RaffAuthError("Not logged in");
        nlohmann::json p={{"channel",channel},{"message",message},{"session_token",sessionToken},{"ownerid",ownerid}};
        auto r=post("/api/v1/"+name+"/chatsend",p); auto j=nlohmann::json::parse(r); return j["success"].get<bool>();
    }
    nlohmann::json chatget(const std::string& channel="general"){
        checkInit(); if(sessionToken.empty()) throw RaffAuthError("Not logged in");
        nlohmann::json p={{"channel",channel},{"session_token",sessionToken},{"ownerid",ownerid}};
        auto r=post("/api/v1/"+name+"/chatget",p); auto j=nlohmann::json::parse(r); if(j["success"].get<bool>()) return j["messages"]; throw RaffAuthError("chatget failed");
    }
    std::string getSessionToken() const { return sessionToken; }
    std::string expirydaysleft(const std::string& type, int idx=0){ checkInit(); return "0"; }
};
} // ns
