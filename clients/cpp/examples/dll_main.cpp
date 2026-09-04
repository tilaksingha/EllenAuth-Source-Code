// RAFF AUTH — C++ DLL Example (Class Library)
// Target: WITHIN windows apps: dll
// Build: g++ -shared dll_main.cpp -o RaffAuth.dll -lcurl
/*
#include "../raff_auth.hpp"
#include <string>
#ifdef _WIN32
#include <windows.h>
#define EXPORT extern "C" __declspec(dllexport)
#else
#define EXPORT extern "C"
#endif

static RaffAuth::RaffAuth* g_auth = nullptr;

// Host EXE must call this first (spec 4 params)
EXPORT bool Raff_Init(const char* name, const char* ownerid, const char* secret, const char* version, const char* api_url){
    try{
        delete g_auth;
        g_auth = new RaffAuth::RaffAuth(name, ownerid, secret, version ? version : "1.0", api_url ? api_url : "http://localhost:8000");
        return g_auth->init();
    }catch(...){ return false; }
}
EXPORT bool Raff_Authenticate(const char* key){
    if(!g_auth) return false;
    try{
        g_auth->license(key);
        return g_auth->validate();
    }catch(...){ return false; }
}
EXPORT bool Raff_Validate(){
    if(!g_auth) return false;
    return g_auth->validate();
}
EXPORT const char* Raff_GetVar(const char* var_id){
    if(!g_auth) return nullptr;
    try{
        static std::string cache;
        cache = g_auth->var(var_id);
        return cache.c_str();
    }catch(...){ return nullptr; }
}
// Host C# EXE: [DllImport("RaffAuth.dll")] static extern bool Raff_Authenticate(string key);
// Host C++ EXE: LoadLibrary("RaffAuth.dll"); auto fn=(bool(*)(const char*))GetProcAddress(...);
*/
