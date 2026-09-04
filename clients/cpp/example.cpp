/*
 * RAFF AUTH - C++ Example (EXE & DLL)
 * Compile: g++ example.cpp -lcurl -o raff_example
 * Requires: libcurl, nlohmann/json.hpp (https://github.com/nlohmann/json)
 */

#include "raff_auth.hpp"
#include <iostream>

#ifdef _WIN32
// Export for DLL
extern "C" __declspec(dllexport) bool Raff_Authenticate(const char* key) {
    try {
        RaffAuth::RaffAuth auth("MyApp", "your_secret_here", "1.0", "http://localhost:8000");
        auth.init();
        auth.license(key);
        return auth.validateSession();
    } catch (std::exception& e) {
        return false;
    }
}
#endif

int main() {
    RaffAuth::RaffAuth auth("MyApp", "your_secret_here", "1.0", "http://localhost:8000");

    try {
        auth.init();
        std::cout << "[+] Initialized\n";
    } catch (std::exception& e) {
        std::cerr << "[-] Init failed: " << e.what() << "\n";
        return 1;
    }

    try {
        auto res = auth.license("RAFF-XXXX-XXXX-XXXX-XXXX");
        std::cout << "[+] License valid: " << res.dump(2) << "\n";
        std::cout << "    Session: " << auth.getSessionToken().substr(0,16) << "...\n";
        std::cout << "    Validate: " << (auth.validateSession() ? "true" : "false") << "\n";

        // Fetch remote var
        // std::string invite = auth.var("discord_invite");
        // std::cout << "Var: " << invite << "\n";

    } catch (std::exception& e) {
        std::cerr << "[-] Auth failed: " << e.what() << "\n";
        return 1;
    }

    std::cout << "[+] Access granted - continue to main app\n";
    return 0;
}
