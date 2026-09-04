/*
 * RAFF AUTH — C++ SDK (rewritten, KeyAuth-style, header-only)
 * Spec: RaffAuth(name, ownerid, secret, version, api_url)
 * Targets: EXE, DLL
 * Deps: libcurl + nlohmann/json
 */
#pragma once
#include <string>
#include <stdexcept>
#include <curl/curl.h>
#include <nlohmann/json.hpp>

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
        CURLcode rc=curl_easy_perform(curl); long code=0; curl_easy_getinfo(curl,CURLINFO_RESPONSE_CODE,&code);
        curl_slist_free_all(h); curl_easy_cleanup(curl);
        if(rc!=CURLE_OK) throw RaffAuthError(std::string("Network: ")+curl_easy_strerror(rc));
        if(code>=400){
            try{ auto j=nlohmann::json::parse(resp); std::string m=j.contains("detail")?j["detail"].get<std::string>():j.contains("message")?j["message"].get<std::string>():resp; throw RaffAuthError(m);}catch(nlohmann::json::exception&){ throw RaffAuthError("HTTP "+std::to_string(code)+": "+resp); }
        }
        return resp;
    }
public:
    RaffAuth(const std::string& n,const std::string& oid,const std::string& s,const std::string& v="1.0",const std::string& url="http://localhost:8000"):name(n),ownerid(oid),secret(s),version(v),apiUrl(url){ if(!apiUrl.empty()&&apiUrl.back()=='/') apiUrl.pop_back(); }
    static std::string GetHWID(){
        char buf[256]={0};
#ifdef _WIN32
        DWORD sz=sizeof(buf); GetComputerNameA(buf,&sz);
#else
        gethostname(buf,sizeof(buf));
#endif
        std::string raw=std::string(buf)+std::to_string(std::hash<std::string>{}(buf));
        unsigned char h[32]={0}; for(size_t i=0;i<raw.size();++i) h[i%32]^=raw[i];
        char out[33]={0}; for(int i=0;i<16;++i) sprintf(out+i*2,"%02x",h[i]); return std::string(out);
    }
    bool init(){
        nlohmann::json p={{"version",version},{"secret",secret}};
        auto r=post("/api/v1/"+name+"/init",p);
        auto j=nlohmann::json::parse(r); if(j["success"].get<bool>()){ inited=true; return true; } throw RaffAuthError(j["message"].get<std::string>());
    }
    nlohmann::json license(const std::string& key,const std::string& hwid=""){
        std::string hw=hwid.empty()?GetHWID():hwid;
        nlohmann::json p={{"key",key},{"hwid",hw},{"version",version}};
        auto r=post("/api/v1/"+name+"/license",p);
        auto j=nlohmann::json::parse(r); if(j["success"].get<bool>()){ sessionToken=j["session_token"].get<std::string>(); return j; } throw RaffAuthError(j["message"].get<std::string>());
    }
    std::string var(const std::string& vid){
        nlohmann::json p={{"var_id",vid},{"session_token",sessionToken}};
        auto r=post("/api/v1/"+name+"/var",p);
        auto j=nlohmann::json::parse(r); if(j["success"].get<bool>()) return j["data"]["value"].get<std::string>(); throw RaffAuthError(j["message"].get<std::string>());
    }
    bool validate(){
        if(sessionToken.empty()) return false;
        nlohmann::json p={{"session_token",sessionToken}};
        try{ auto r=post("/api/v1/"+name+"/session/validate",p); auto j=nlohmann::json::parse(r); return j["success"].get<bool>(); }catch(...){ return false; }
    }
    std::string getSessionToken() const { return sessionToken; }
};
} // ns
