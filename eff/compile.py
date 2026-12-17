from pathlib import Path
from subprocess import run
p=Path(__file__).parent
s=(p.parent/'bench/sim.cpp').read_text().replace('double *out){','double *out,double *sr,double *sp,double *cdf,double *latent){')
s=s.replace('auto game=[&](int a,int b){return rand01()<pp[a*30+b]?a:b;};','''double u[30];
 auto win=[&](int a,int b,double* m,double* sd){
 int ix=a*30+b;
 int q=std::clamp(int(500.5+100*(m[ix]+u[a]-u[b])/sd[ix]),0,1000);
 return rand01()<cdf[q];};
 auto game=[&](int a,int b){return win(a,b,pp,sp)?a:b;};''')
s=s.replace('memcpy(H,played,sizeof(H));','''for(int j=0;j<30;j+=2){
 double r=sqrt(-2*log(max(rand01(),1e-15))),theta=6.283185307179586*rand01();
 u[j]=r*cos(theta)*latent[j];u[j+1]=r*sin(theta)*latent[j+1];}
 memcpy(H,played,sizeof(H));''').replace('rand01()<pr[a*30+b]','win(a,b,pr,sr)')
assert 'latent[j]' in s and 'win(a,b,pr,sr)' in s
run(['g++','-std=c++17','-fPIC','-O3','-shared','-static-libstdc++','-static-libgcc','-x','c++','-','-o',str(p/'eff.so')],input=s.encode(),check=True)
