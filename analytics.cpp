#include <iostream>
#include <iomanip>
#include <map>
#include <string>
#include <tuple>
#include <cmath>
#include <vector>
#include <algorithm>
struct Stats {int b=0,s=0; double buy=0,sell=0; std::vector<double> delays;};
int main(){std::map<std::pair<std::string,std::string>,Stats> groups; std::string addr,quote,side; double amount,delay; while(std::cin>>addr>>quote>>side>>amount>>delay){if((side!="BUY"&&side!="SELL")||!std::isfinite(amount)||amount<0)continue; auto &v=groups[{addr,quote}]; if(side=="BUY"){v.b++;v.buy+=amount;}else{v.s++;v.sell+=amount;}if(delay>=0&&std::isfinite(delay))v.delays.push_back(delay);} std::cout<<std::setprecision(15);for(auto &p:groups){auto &v=p.second;std::sort(v.delays.begin(),v.delays.end());auto n=v.delays.size();double median=n?(v.delays[(n-1)/2]+v.delays[n/2])/2:-1;std::cout<<p.first.first<<'\t'<<p.first.second<<'\t'<<v.b<<'\t'<<v.s<<'\t'<<v.buy<<'\t'<<v.sell<<'\t'<<median<<'\n';}}
