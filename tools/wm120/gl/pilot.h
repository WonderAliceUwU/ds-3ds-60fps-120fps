// --pilot PATH(text: x z per line) --pilotout FILE : drive driver 0 along the path; the keys go to FILE for --keys. Options "--pilotmode N": 1 drift often, 2 also use items
struct Pilot{ std::vector<std::pair<double,double>> p; FILE*o=nullptr; int mode=0; size_t at=0; u32 last=0; double since=0; long n=0; int drift=0; double ox=0,oz=0; int dr3=0;u32 d3=0;int stuck=0,rev=0;int ph4=0,k4=0,cool=0;u32 d4=0;
 void Load(const std::string&f){std::ifstream q(f);double x,z;while(q>>x>>z)p.push_back({x,z});}
 u32 Step(NDS*n9,double t){ auto R=[&](u32 a){return (s32)n9->ARM9Read32(a);}; u32 d=R(0x0217ACF8); if((d>>24)!=2)return 0; double x=R(d+0x80)/4096.0,z=R(d+0x88)/4096.0,dx=R(d+0x50)/4096.0,dz=R(d+0x58)/4096.0; n++;
  double best=1e30;size_t b=at; for(size_t kk=0;kk<p.size();kk++){size_t k=(at+kk)%p.size();size_t far=std::min(kk,p.size()-kk);double e=(n>1&&far>40?1.0:0.0)*4e4+(p[k].first-x)*(p[k].first-x)+(p[k].second-z)*(p[k].second-z);if(e<best){best=e;b=k;}} at=b;
  size_t j=b;double acc=0;while(acc<90){size_t k=(j+1)%p.size();acc+=hypot(p[k].first-p[j].first,p[k].second-p[j].second);j=k;if(j==b)break;}
  double tx=p[j].first-x,tz=p[j].second-z,l=hypot(tx,tz)+1e-9,c=(dz*tx-dx*tz)/l,dot=(dx*tx+dz*tz)/l; u32 m=1; if(c>0.06||dot<0)m|=c>0?0x20:0x10; else if(c<-0.06)m|=0x10;
  if(mode>=1){ if(drift>0){drift--;m|=0x100;if(drift%16<6){} } else if(fabs(c)>0.22&&dot>0){drift=90;} }
  if(mode==3&&dr3==0&&fabs(c)>0.17&&dot>0){dr3=130;d3=c>0?0x20:0x10;} if(mode==3&&dr3>0){dr3--; if((d3==0x20&&c<-0.5)||(d3==0x10&&c>0.5))dr3=0; int ph=dr3%16; m=1|0x100|(ph<9||dr3>100?d3:0x30^d3);}
  if(mode>=4){ int in=d4==0x20?1:-1; double q=c*in; m&=~0x100u; if(ph4==0){ if(n>420&&cool--<=0&&dot>0&&fabs(c)>0.04){ph4=1;d4=c>0?0x20:0x10;k4=0;} }
   if(ph4==1){ k4++; m=1|0x100|d4; if(k4>24){ int w=k4%14; bool out=w<6; if(q<-0.10)out=w<10; if(q>0.35)out=w<4; m=1|0x100|(out?(d4^0x30):d4); } if(k4>40&&(q<-0.35||k4>(mode==5?400:230))){ph4=0;cool=25;} } }
  if(mode==2&&n%180<6)m|=0x200; if(n%30==0){ stuck=(n>420&&hypot(x-ox,z-oz)<12)?stuck+1:0; ox=x;oz=z; if(stuck>=3){rev=70;stuck=0;} } if(rev>0){rev--; m=2|((m&0x20)?0x10:0x20);} return m; }
};
static Pilot gP;
