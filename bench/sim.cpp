#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <numeric>
using namespace std;
// ATL BOS BKN CHA CHI CLE DET IND MIA MIL NYK ORL PHI TOR WAS
// DAL DEN GSW HOU LAC LAL MEM MIN NOP OKC PHX POR SAC SAS UTA
static const int divs[]={0,1,1,0,2,2,2,2,0,2,1,0,1,1,0,3,4,5,3,5,5,3,4,3,4,5,4,5,3,4};
extern "C" void paths(int year,int neutral,int trials,uint64_t rng,int n,int *games,int *played,double *pr,double *pp,double *out){
 int gp[30]={},tot[900]={},divgp[30]={},confgp[30]={};
 for(int i=0;i<30;i++)for(int j=0;j<30;j++)tot[i*30+j]=played[i*30+j]+played[j*30+i];
 for(int k=0;k<n;k++){int a=games[2*k],b=games[2*k+1];tot[a*30+b]++;tot[b*30+a]++;}
 for(int i=0;i<30;i++)for(int j=0;j<30;j++){
 int cnt=tot[i*30+j];gp[i]+=cnt;if(divs[i]==divs[j])divgp[i]+=cnt;if(i/15==j/15)confgp[i]+=cnt;}
 auto rand01=[&](){rng^=rng>>12;rng^=rng<<25;rng^=rng>>27;return ((rng*2685821657736338717ULL)>>11)*0x1.0p-53;};
 auto game=[&](int a,int b){return rand01()<pp[a*30+b]?a:b;};
 int H[900],w[30],dw[30],cw[30],rank[30];double tie[30],pct[30];
 for(int it=0;it<trials;it++){
 memcpy(H,played,sizeof(H));
 for(int k=0;k<n;k++){
 int a=games[2*k],b=games[2*k+1];
 H[rand01()<pr[a*30+b]?a*30+b:b*30+a]++;
 }
 int leader[6]={-1,-1,-1,-1,-1,-1};
 for(int i=0;i<30;i++){
 rank[i]=i;tie[i]=rand01();w[i]=dw[i]=cw[i]=0;
 for(int j=0;j<30;j++){int c=H[i*30+j];w[i]+=c;if(divs[i]==divs[j])dw[i]+=c;if(i/15==j/15)cw[i]+=c;}
 pct[i]=w[i]/double(gp[i]);out[i*14]+=w[i];out[i*14+1]+=gp[i]-w[i];
 int &l=leader[divs[i]];
 if(l<0||pct[i]>pct[l]||(pct[i]==pct[l]&& (H[i*30+l]>H[l*30+i]||(H[i*30+l]==H[l*30+i]&&tie[i]>tie[l]))))l=i;
 }
 auto division=[&](int a){return leader[divs[a]]==a;};
 auto ahead=[&](int a,int b){
 if(pct[a]!=pct[b])return pct[a]>pct[b];
 if(year<=2015&&division(a)!=division(b))return division(a);
 if(H[a*30+b]!=H[b*30+a])return H[a*30+b]>H[b*30+a];
 if(division(a)!=division(b))return division(a);
 if(divs[a]==divs[b]&&dw[a]*divgp[b]!=dw[b]*divgp[a])return dw[a]*divgp[b]>dw[b]*divgp[a];
 if(a/15==b/15&&cw[a]*confgp[b]!=cw[b]*confgp[a])return cw[a]*confgp[b]>cw[b]*confgp[a];
 return tie[a]>tie[b];};
 auto series=[&](int a,int b,bool finals){
 if(!ahead(a,b))swap(a,b);
 int wins=0;
 for(int k=0;k<7;k++){bool home=k<2||k==6||k==(finals&&year<2014?5:4);wins+=(home?game(a,b):game(b,a))==a;}
 return wins>=4?a:b;
 };
 int champs[2];
 for(int z=0;z<2;z++){
 int *r=rank+15*z;
 sort(r,r+15,[&](int a,int b){return pct[a]>pct[b]||(pct[a]==pct[b]&&tie[a]>tie[b]);});
 for(int lo=0,hi;lo<15;lo=hi){
 hi=lo+1;while(hi<15&&pct[r[lo]]==pct[r[hi]])hi++;
 if(hi-lo==2&&ahead(r[lo+1],r[lo]))swap(r[lo],r[lo+1]);
 if(hi-lo>2){
 double key[30];
 for(int k=lo;k<hi;k++){int a=r[k],won=0,num=0;for(int j=lo;j<hi;j++){won+=H[a*30+r[j]];num+=tot[a*30+r[j]];}
 key[a]=2*division(a)+double(won)/max(1,num)+tie[a]*1e-7;}
 sort(r+lo,r+hi,[&](int a,int b){return key[a]>key[b];});}
 }
 if(year<=2015){int first=-1,pos=0;for(int k=0;k<15;k++)if(!division(r[k])){first=r[k];break;}
 int copy[15];for(int k=0;k<15;k++)if(division(r[k])||r[k]==first)copy[pos++]=r[k];
 for(int k=0;k<15;k++)if(!division(r[k])&&r[k]!=first)copy[pos++]=r[k];memcpy(r,copy,sizeof(copy));}
 for(int k=0;k<15;k++)out[14*r[k]+2]+=k+1;
 if(neutral>=2&&year>=2020){
 r[6]=games[2*n+2*z];r[7]=games[2*n+2*z+1];
 }else if(year>=2021){
 int x=game(r[6],r[7]),loser=x==r[6]?r[7]:r[6];r[6]=x;r[7]=game(loser,game(r[8],r[9]));
 }else if(year==2020&&neutral){
 int a=r[7],b=r[8];if((2*w[a]-gp[a])-(2*w[b]-gp[b])<=8&&game(a,b)==b&&game(b,a)==b)r[7]=b;
 }
 int q[4];for(int k=0;k<8;k++){out[14*r[k]+3]++;out[14*r[k]+6+k]++;}
 for(int k=0;k<4;k++)q[k]=series(r[k],r[7-k],false);
 champs[z]=series(series(q[0],q[3],false),series(q[1],q[2],false),false);
 out[14*champs[z]+4]++;
 }
 out[14*series(champs[0],champs[1],true)+5]++;
 }
}
