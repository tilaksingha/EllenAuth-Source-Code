// RAFF AUTH — C++ EXE Example (Windows executable)
// Target: WITHIN windows apps and executables: exe
// Spec: name, ownerid, secret, version
// Build: g++ exe_main.cpp -lcurl -o raff_exe
/*
#include "../raff_auth.hpp"
#include <iostream>
int main(){
    RaffAuth::RaffAuth auth("MyApp","123456789012345678","paste_secret_64_hex","1.0","http://localhost:8000");
    try{ auth.init(); std::cout<<"[RAFF] Init OK\n"; }catch(std::exception& e){ std::cerr<<"Init failed: "<<e.what()<<"\n"; return 1; }
    std::string key; std::cout<<"Enter license RAFF-XXXX-XXXX-XXXX-XXXX: "; std::cin>>key;
    try{
        auto res=auth.license(key);
        std::cout<<"[RAFF] License OK "<<res.dump(2)<<"\n";
        std::cout<<"Session "<<auth.getSessionToken().substr(0,12)<<" validated="<<(auth.validate()?"true":"false")<<"\n";
    }catch(std::exception& e){ std::cerr<<"Auth failed: "<<e.what()<<"\n"; return 1; }
    std::cout<<"[RAFF] Access granted - run protected EXE code\n";
    return 0;
}
*/
