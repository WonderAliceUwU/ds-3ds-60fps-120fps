// Runs a game in the core without a screen, on a computer. host ROM --secs S [--save F] [--keys "t:MASKHEX:dur,..."] [--shot t1,t2,...] [--out PREFIX] [--codes codes.txt] [--watch ADDR,...] [--state-in F] [--state-out F (at the end)]
// Times are in emulated seconds, so the same script means the same at x1 and x2.
// Environment: REFRESH=1|2 ARM9X=1|2|4 or 0 (4 at 120 Hz, else 2), TH2D=0 (with NULL3D=2: draw the 2D on the emulator's thread), NOSKIP=1 (run through the time both CPUs wait), SUM=1 (print a checksum of every picture and of the sound)
// WIDE=342 with WIDESCREENS=1 (top), 2 (bottom) or 3: room for wider screens (0x04FFFA84) and a 3D view that wide. --full then writes pictures of WIDE*GLSCALE x 386*GLSCALE
// Built with -DPROFILE=ON it runs the JIT and records which code runs to LLVM_PROFILE_FILE; NULL3D=1 leaves the software 3D renderer out, NULL3D=2 also draws the 2D as for OpenGL (see tools/pgo)
#include "NDS.h"
#include "NDSCart.h"
#include "GPU.h"
#include "SPU.h"
#include "Args.h"
#include "Savestate.h"
#include "Platform.h"
#include "ARCodeFile.h"
#include <cstdarg>
#include <algorithm>
#include <unistd.h>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <iterator>
#include <sstream>
#include <map>
#include <mutex>
#include <condition_variable>
#include <thread>
#include <chrono>
#include <OpenGL/OpenGL.h>
#include "GPU3D_OpenGL.h"
using namespace melonDS;
FILE* gTrace=nullptr;
#include <cmath>
#include "pilot.h"
static int Env(const char* n,int d){const char*v=getenv(n);return v?atoi(v):d;}
namespace melonDS::Platform {
u32 RequestedDisplayRefresh(){return Env("REFRESH",0);} static u32 Now=1; void SetDisplayRefresh(u32 r){Now=r;} u32 RequestedARM9Speed(u32 r){int x=Env("ARM9X",1);return x?x:r==2?4:2;} bool Wants2DThread(){return Env("TH2D",1);}
void SignalStop(StopReason r,void*){printf("STOP %d\n",(int)r);}
std::string GetLocalFilePath(const std::string&f){return f;}
FileHandle* OpenFile(const std::string&,FileMode){return nullptr;} FileHandle* OpenLocalFile(const std::string&,FileMode){return nullptr;}
bool FileExists(const std::string&){return false;} bool LocalFileExists(const std::string&){return false;}
bool CheckFileWritable(const std::string&){return false;} bool CheckLocalFileWritable(const std::string&){return false;}
bool CloseFile(FileHandle*){return true;} bool IsEndOfFile(FileHandle*){return true;} bool FileReadLine(char*,int,FileHandle*){return false;}
bool FileSeek(FileHandle*,s64,FileSeekOrigin){return false;} void FileRewind(FileHandle*){} u64 FileRead(void*,u64,u64,FileHandle*){return 0;}
bool FileFlush(FileHandle*){return true;} u64 FileWrite(const void*,u64,u64,FileHandle*){return 0;} u64 FileWriteFormatted(FileHandle*,const char*,...){return 0;} u64 FileLength(FileHandle*){return 0;}
u64 FilePosition(FileHandle*){return 0;}
void Log(LogLevel l,const char*f,...){if(l<LogLevel::Warn)return;va_list a;va_start(a,f);vfprintf(stderr,f,a);va_end(a);}
struct Thread{std::thread t;}; Thread* Thread_Create(std::function<void()> f){return new Thread{std::thread(f)};} void Thread_Free(Thread*t){if(t->t.joinable())t->t.detach();delete t;} void Thread_Wait(Thread*t){t->t.join();}
struct Semaphore{std::mutex m;std::condition_variable c;int n=0;}; Semaphore*Semaphore_Create(){return new Semaphore;} void Semaphore_Free(Semaphore*s){delete s;} void Semaphore_Reset(Semaphore*s){std::lock_guard l(s->m);s->n=0;}
void Semaphore_Wait(Semaphore*s){std::unique_lock l(s->m);s->c.wait(l,[&]{return s->n>0;});s->n--;} bool Semaphore_TryWait(Semaphore*s,int ms){std::unique_lock l(s->m);if(!s->c.wait_for(l,std::chrono::milliseconds(ms),[&]{return s->n>0;}))return false;s->n--;return true;}
void Semaphore_Post(Semaphore*s,int c){{std::lock_guard l(s->m);s->n+=c;}s->c.notify_all();}
struct Mutex{std::mutex m;}; Mutex*Mutex_Create(){return new Mutex;} void Mutex_Free(Mutex*m){delete m;} void Mutex_Lock(Mutex*m){m->m.lock();} void Mutex_Unlock(Mutex*m){m->m.unlock();} bool Mutex_TryLock(Mutex*m){return m->m.try_lock();}
void Sleep(u64 us){std::this_thread::sleep_for(std::chrono::microseconds(us));}
u64 GetMSCount(){return 0;} u64 GetUSCount(){return 0;}
void WriteNDSSave(const u8*,u32,u32,u32,void*){} void WriteGBASave(const u8*,u32,u32,u32,void*){} void WriteFirmware(const Firmware&,u32,u32,void*){} void WriteDateTime(int,int,int,int,int,int,void*){}
void MP_Begin(void*){} void MP_End(void*){} int MP_SendPacket(u8*,int,u64,void*){return 0;} int MP_RecvPacket(u8*,u64*,void*){return 0;} int MP_SendCmd(u8*,int,u64,void*){return 0;} int MP_SendReply(u8*,int,u64,u16,void*){return 0;} int MP_SendAck(u8*,int,u64,void*){return 0;} int MP_RecvHostPacket(u8*,u64*,void*){return 0;} u16 MP_RecvReplies(u8*,u64,u16,void*){return 0;}
int Net_SendPacket(u8*,int,void*){return 0;} int Net_RecvPacket(u8*,void*){return 0;} void Camera_Start(int,void*){} void Camera_Stop(int,void*){} void Camera_CaptureFrame(int,u32*,int,int,bool,void*){}
void Mic_Start(void*){} void Mic_Stop(void*){} int Mic_ReadInput(s16*,int,void*){return 0;}
AACDecoder*AAC_Init(){return nullptr;} void AAC_DeInit(AACDecoder*){} bool AAC_Configure(AACDecoder*,int,int){return false;} bool AAC_DecodeFrame(AACDecoder*,const void*,int,void*,int){return false;}
bool Addon_KeyDown(KeyType,void*){return false;} void Addon_RumbleStart(u32,void*){} void Addon_RumbleStop(void*){} float Addon_MotionQuery(MotionQueryType,void*){return 0;}
DynamicLibrary*DynamicLibrary_Load(const char*){return nullptr;} void DynamicLibrary_Unload(DynamicLibrary*){} void*DynamicLibrary_LoadFunction(DynamicLibrary*,const char*){return nullptr;}
}
static std::vector<double> Nums(const std::string&s){std::vector<double>r;std::stringstream q(s);std::string x;while(getline(q,x,','))r.push_back(atof(x.c_str()));return r;}
#ifdef PROFILE
#include "GPU3D_Soft.h"
extern "C" int __llvm_profile_write_file(void);
struct Null3D:SoftRenderer{void RenderFrame(GPU&)override{} void VCount144(GPU&)override{} void RestartFrame(GPU&)override{}};
struct NullGL:Renderer3D{NullGL():Renderer3D(true){} u32 line[1024]{}; void Reset(GPU&)override{} void RenderFrame(GPU&)override{} u32*GetLine(int)override{return line;}};
#endif
int main(int c,char**v){
 std::map<std::string,std::string> o; for(int i=2;i+1<c;i+=2)o[v[i]]=v[i+1];
 std::ifstream f(v[1],std::ios::binary); std::vector<u8> rom((std::istreambuf_iterator<char>(f)),{});
 NDSArgs a; a.JIT=std::nullopt;
#ifdef PROFILE
 a.JIT=JITArgs{};
#endif
 auto nds=std::make_unique<NDS>(std::move(a),nullptr);
 NDSCart::NDSCartArgs ca; if(o.count("--save")){std::ifstream s(o["--save"],std::ios::binary);std::vector<u8> d((std::istreambuf_iterator<char>(s)),{});ca.SRAMLength=d.size();ca.SRAM=std::make_unique<u8[]>(d.size());memcpy(ca.SRAM.get(),d.data(),d.size());}
#ifdef PROFILE
 if(Env("NULL3D",0)==2)nds->SetRenderer3D(std::make_unique<NullGL>());else if(Env("NULL3D",0))nds->SetRenderer3D(std::make_unique<Null3D>());
#endif
 const int gs=Env("GLSCALE",1),vw=Env("WIDE",256),vo=(vw-256)/2; GLuint gt[2]={}; std::vector<u32> gb(vw*gs*386*gs);
 {CGLPixelFormatAttribute at[]={kCGLPFAOpenGLProfile,(CGLPixelFormatAttribute)kCGLOGLPVersion_GL4_Core,kCGLPFAAccelerated,(CGLPixelFormatAttribute)0};CGLPixelFormatObj pf;GLint n;CGLContextObj cx;if(CGLChoosePixelFormat(at,&pf,&n)||!pf||CGLCreateContext(pf,nullptr,&cx)){fprintf(stderr,"no GL\n");return 3;}CGLSetCurrentContext(cx);
  auto r=GLRenderer::New(); if(!r){fprintf(stderr,"GLRenderer failed\n");return 3;} r->SetRenderSettings(Env("GLBETTER",0),gs,vw); glGenTextures(2,gt); for(int i=0;i<2;i++){glBindTexture(GL_TEXTURE_2D,gt[i]);glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA8,vw*gs,386*gs,0,GL_RGBA,GL_UNSIGNED_BYTE,nullptr);glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_NEAREST);r->SetOutputTexture(i,gt[i]);} nds->SetRenderer3D(std::move(r)); {int a,b;while(nds->GPU.GetRenderer3D().NeedsShaderCompile())nds->GPU.GetRenderer3D().ShaderCompileStep(a,b);} if(GLenum e=glGetError())fprintf(stderr,"setup error %x\n",e); printf("GL %s\n",glGetString(GL_RENDERER));}
 nds->SetNDSCart(NDSCart::ParseROM(rom.data(),rom.size(),nullptr,std::move(ca)));
 if(vw!=256){nds->GPU.SetWideRoom(vw,Env("WIDESCREENS",1));nds->GPU.GPU3D.SetViewWidth(vw);} nds->Reset(); nds->SetupDirectBoot("game.nds");  nds->Start(); nds->SkipsHaltedTime=!Env("NOSKIP",0); const bool sum=Env("SUM",0); u64 hash=1469598103934665603ull; const auto Mix=[&](const void*p,size_t n){const u32*q=(const u32*)p;for(size_t i=0;i<n/4;i++)hash=(hash^q[i])*1099511628211ull;};
 if(o.count("--codes")){std::ifstream q(o["--codes"]);std::string l;ARCode code{};code.Enabled=true;while(getline(q,l)){u32 x,y;if(l.empty()||l[0]=='#'||sscanf(l.c_str(),"%x %x",&x,&y)!=2)continue;code.Code.push_back(x);code.Code.push_back(y);}nds->AREngine.Cheats.push_back(code);}
 if(o.count("--state-in")){std::ifstream q(o["--state-in"],std::ios::binary);std::vector<u8> d((std::istreambuf_iterator<char>(q)),{});Savestate st(d.data(),(u32)d.size(),false);printf("state in: %d\n",(int)nds->DoSavestate(&st));}
 double R=Env("REFRESH",0),secs=atof(o["--secs"].c_str()); auto shots=Nums(o["--shot"]); size_t si=0,di=0; auto dumps=Nums(o["--dump"]);
 struct K{double t;u32 m;double d;}; std::vector<K> ks; {if(o.count("--keysfile")){std::ifstream kf(o["--keysfile"]);o["--keys"]=std::string((std::istreambuf_iterator<char>(kf)),{});} std::stringstream q(o["--keys"]);std::string x;while(getline(q,x,',')){K k;sscanf(x.c_str(),"%lf:%x:%lf",&k.t,&k.m,&k.d);ks.push_back(k);}}
 FILE*cf=o.count("--clipout")?fopen(o["--clipout"].c_str(),"wb"):nullptr; std::vector<std::pair<double,double>> cl; {std::stringstream q(o["--clip"]);std::string x;double p,r;while(getline(q,x,','))if(sscanf(x.c_str(),"%lf:%lf",&p,&r)==2)cl.push_back({p,r});}
 FILE*gf=o.count("--geomout")?fopen(o["--geomout"].c_str(),"wb"):nullptr; std::vector<std::pair<double,double>> gl; {std::stringstream q(o["--geom"]);std::string x;double p,r;while(getline(q,x,','))if(sscanf(x.c_str(),"%lf:%lf",&p,&r)==2)gl.push_back({p,r});}
 std::vector<u32> w;{std::stringstream q(o["--watch"]);std::string x;while(getline(q,x,','))w.push_back(strtoul(x.c_str(),0,16));}
 if(o.count("--pilot")){gP.Load(o["--pilot"]);gP.mode=atoi(o["--pilotmode"].c_str());gP.o=fopen(o["--pilotout"].c_str(),"w");} u32 pm=0;double pt=0;
 long samples=0,lag=0; double energy=0; std::vector<u32> prev(256*192*2); long same=0,frames=0,wsame=0,wn=0; auto t0=std::chrono::steady_clock::now();
 FILE*wav=o.count("--wav")?fopen(o["--wav"].c_str(),"wb"):nullptr;
 double rep=atof(getenv("REP")?getenv("REP"):"5"),nextrep=rep,clock_=0; long fast=0,fr0=0,fa0=0;

 struct Rg{bool d;u32 a,o,n;}; std::vector<Rg> rg; {std::stringstream q(o["--ranges"]);std::string x;while(getline(q,x,',')){Rg r{x[0]=='*',0,0,4};const char*p=x.c_str()+r.d;char*e;r.a=strtoul(p,&e,16);if(*e=='+')r.o=strtoul(e+1,&e,16);if(*e==':')r.n=strtoul(e+1,&e,16);rg.push_back(r);}}
 FILE*lg=o.count("--log")?fopen(o["--log"].c_str(),"wb"):nullptr;
 double ta=1e9,tb=0; if(o.count("--trace"))sscanf(o["--trace"].c_str(),"%lf:%lf",&ta,&tb); FILE*tf=o.count("--traceout")?fopen(o["--traceout"].c_str(),"wb"):nullptr;
 for(;;){ double t=clock_; gTrace=(tf&&t>=ta&&t<tb)?tf:nullptr; if(tf&&t>=tb){fclose(tf);tf=nullptr;}if(t>=secs)break; u32 m=0xFFF; bool touch=false; for(auto&k:ks)if(t>=k.t&&t<k.t+k.d){ if(k.m&0x80000000u){nds->TouchScreen((k.m>>8)&0xFF,k.m&0xFF);touch=true;} else m&=~k.m; }
  if(gP.o){u32 q=gP.Step(nds.get(),t);if(q!=pm){if(pm)fprintf(gP.o,"%.5f:%x:%.5f,",pt-.002,pm,t-pt);pm=q;pt=t;}m&=~q;}
  if(!touch)nds->ReleaseScreen(); nds->SetKeyMask(m); nds->RunFrame(); frames++; clock_+=1/(59.8260982880808*Platform::Now); if(Platform::Now==2)fast++; lag=nds->NumLagFrames;
  s16 b[8192]; int n; while((n=nds->SPU.ReadOutput(b,4096))>0){samples+=n; if(sum)Mix(b,4*n); if(wav)fwrite(b,4,n,wav);}
  static std::vector<u32> GA(256*192),GB(256*192); {GLint pb=0,ot=0;glGetIntegerv(GL_PIXEL_PACK_BUFFER_BINDING,&pb);glGetIntegerv(GL_TEXTURE_BINDING_2D,&ot);glBindBuffer(GL_PIXEL_PACK_BUFFER,0);glBindTexture(GL_TEXTURE_2D,gt[nds->GPU.FrontBuffer]);glPixelStorei(GL_PACK_ALIGNMENT,1);glGetTexImage(GL_TEXTURE_2D,0,GL_RGBA,GL_UNSIGNED_BYTE,gb.data());glBindBuffer(GL_PIXEL_PACK_BUFFER,pb);glBindTexture(GL_TEXTURE_2D,ot);const auto P=[&](int x,int y){u32 v=gb[(y*gs+gs/2)*vw*gs+(x+vo)*gs+gs/2];return 0xFF000000|(v&0xFFFFFF);};for(int y=0;y<192;y++)for(int x=0;x<256;x++){GA[y*256+x]=P(x,y);GB[y*256+x]=P(x,y+194);} static FILE*ff=o.count("--fullout")?fopen(o["--fullout"].c_str(),"wb"):nullptr; static double fa=0,fb_=0; static int fi=o.count("--full")?sscanf(o["--full"].c_str(),"%lf:%lf",&fa,&fb_):0; if(ff&&t>=fa&&t<fb_){fwrite(gb.data(),4,gb.size(),ff);fflush(ff);} GLenum e=glGetError(); static int ne=0; if(e&&ne++<3)fprintf(stderr,"GL error %x\n",e);} auto*A=GA.data(),*B=GB.data();
  bool eq=!memcmp(prev.data(),A,256*192*4)&&!memcmp(prev.data()+256*192,B,256*192*4); same+=eq; wsame+=eq; wn++; if(sum){Mix(A,256*192*4);Mix(B,256*192*4);if(frames%600==0)printf("S %ld %016llx\n",frames,(unsigned long long)hash);} memcpy(prev.data(),A,256*192*4);memcpy(prev.data()+256*192,B,256*192*4);
  if(lg){fwrite(&t,8,1,lg);u32 z[2]={Platform::Now,(u32)nds->NumLagFrames};fwrite(z,8,1,lg);for(auto&r:rg){u32 a=r.a;if(r.d)a=nds->ARM9Read32(a);a+=r.o;if((a>>24)==2){a&=0x3FFFFF;u32 n=std::min(r.n,0x400000-a);fwrite(nds->MainRAM+a,1,n,lg);for(u32 i=n;i<r.n;i++)fputc(0,lg);}else for(u32 i=0;i<r.n;i++)fputc(0,lg);}}
  for(auto x:w)printf("W %.4f %08X %d\n",t,x,(int)nds->ARM9Read32(x));
  for(;di<dumps.size()&&t>=dumps[di];di++){char p[300];snprintf(p,300,"%s_%05.1f.ram",o["--out"].c_str(),dumps[di]);FILE*g=fopen(p,"wb");fwrite(nds->MainRAM,1,0x400000,g);fclose(g);strcpy(strrchr(p,'.'),".tcm");g=fopen(p,"wb");fwrite(nds->ARM9.DTCM,1,0x4000,g);fwrite(nds->ARM9.ITCM,1,0x8000,g);fclose(g);}
  static FILE*pf=o.count("--picout")?fopen(o["--picout"].c_str(),"wb"):nullptr; if(pf){ u32 hd[8]={(u32)frames,(u32)Platform::Now,*(u32*)&nds->MainRAM[0x3FFC3C],nds->ARM9Read32(nds->ARM9Read32(0x021759AC)+0xE8)}; double tt=t; memcpy(hd+4,&tt,8); u32 h0=0,h1=0; for(int i=0;i<256*192;i++){h0=h0*31+prev[i];h1=h1*31+prev[i+256*192];} hd[6]=h0;hd[7]=h1; fwrite(hd,4,8,pf); fwrite(nds->GPU.OAM,1,2048,pf);
   for(auto*U:{&nds->GPU.GPU2D_A,&nds->GPU.GPU2D_B}){ fwrite(&U->DispCnt,4,1,pf); fwrite(U->BGCnt,2,4,pf); fwrite(U->BGXPos,2,4,pf); fwrite(U->BGYPos,2,4,pf); fwrite(U->BGXRef,4,2,pf); fwrite(U->BGYRef,4,2,pf); fwrite(U->BGRotA,2,2,pf); fwrite(U->BGRotB,2,2,pf); fwrite(U->BGRotC,2,2,pf); fwrite(U->BGRotD,2,2,pf); fwrite(U->Win0Coords,1,4,pf); fwrite(U->Win1Coords,1,4,pf); fwrite(U->WinCnt,1,4,pf); u16 e[4]={U->BlendCnt,U->BlendAlpha,U->EVY,U->MasterBrightness}; fwrite(e,2,4,pf);} }
  if(gf)for(auto&c:gl)if(t>=c.first&&t<c.second){auto&G=nds->GPU.GPU3D;std::vector<Polygon*> q(G.RenderPolygonRAM.begin(),G.RenderPolygonRAM.begin()+G.RenderNumPolygons);std::sort(q.begin(),q.end());u32 st=nds->ARM9Read32(nds->ARM9Read32(0x0217AA34)+4);double h[3]={t,(double)st,(double)q.size()};fwrite(h,8,3,gf);
   for(auto*p:q){float x=0,y=0,w=0;for(u32 i=0;i<p->NumVertices;i++){x+=p->Vertices[i]->HiresPosition[0]/16.f;y+=p->Vertices[i]->HiresPosition[1]/16.f;w+=p->Vertices[i]->Position[3]/4096.f;}float n=p->NumVertices;u32 a[4]={p->TexParam,p->TexPalette,p->Attr,p->NumVertices};float b[7]={x/n,y/n,w/n,p->Vertices[0]->HiresPosition[0]/16.f,p->Vertices[0]->HiresPosition[1]/16.f,p->Vertices[1]->HiresPosition[0]/16.f,p->Vertices[1]->HiresPosition[1]/16.f};fwrite(a,4,4,gf);fwrite(b,4,7,gf);if(Env("GEOMC",0)){auto*V=p->Vertices[0];s32 e[8]={V->FinalColor[0]>>3,V->FinalColor[1]>>3,V->FinalColor[2]>>3,V->TexCoords[0],V->TexCoords[1],p->Vertices[2%p->NumVertices]->HiresPosition[0],p->Vertices[2%p->NumVertices]->HiresPosition[1],V->Position[3]};fwrite(e,4,8,gf);}}}
  if(cf)for(auto&c:cl)if(t>=c.first&&t<c.second){u32 st=nds->ARM9Read32(nds->ARM9Read32(0x0217AA34)+4);double h[2]={t,(double)st};fwrite(h,8,2,cf);fwrite(prev.data(),4,prev.size(),cf);}
  if(si<shots.size()&&t>=shots[si]){char p[300];snprintf(p,300,"%s_%05.1f.ppm",o["--out"].c_str(),shots[si]);FILE*g=fopen(p,"wb");fprintf(g,"P6 256 384 255\n");for(u32 x:prev){u8 q[3]={u8(x>>16),u8(x>>8),u8(x)};fwrite(q,3,1,g);}fclose(g);si++;}
  if(clock_>=nextrep){printf("t %5.2f  images %.1f a second, that change %.1f, at 120 Hz %.0f%%\n",nextrep,(frames-fr0)/rep,(wn-wsame)/rep,100.0*(fast-fa0)/(frames-fr0));wsame=wn=0;nextrep+=rep;fr0=frames;fa0=fast;}
 }
 if(Env("PCS",0)){auto&q=nds->ARM9;printf("PC %08X CPSR %08X",q.R[15],q.CPSR);for(int i=0;i<15;i++)printf(" r%d=%08X",i,q.R[i]);u32 sp=q.R[13]&~3;printf("\nstack");for(int i=0;i<64;i++)printf(" %08X",nds->ARM9Read32(sp+4*i));printf("\nIE %08X IF %08X\n",nds->IE[0],nds->IF[0]);} if(cf)fclose(cf); if(gf)fclose(gf); if(lg)fclose(lg); if(gP.o){if(pm)fprintf(gP.o,"%.5f:%x:%.5f,",pt-.002,pm,clock_-pt);fclose(gP.o);}
 if(o.count("--state-out")){Savestate st;nds->DoSavestate(&st);st.Finish();FILE*g=fopen(o["--state-out"].c_str(),"wb");fwrite(st.Buffer(),1,st.Length(),g);fclose(g);}
 double el=std::chrono::duration<double>(std::chrono::steady_clock::now()-t0).count();
 printf("refresh x%g arm9 x%d: %ld frames for %.1f s of console time, %.3f s by its clock; sound %ld samples (%.1f a second); no-input frames %ld; took %.1f s\n",R,Env("ARM9X",1),frames,secs,(double)nds->GetSysClockCycles(0)/33513982.0,samples,samples/secs,lag,el);
 fflush(stdout);
#ifdef PROFILE
 __llvm_profile_write_file();
#endif
 if(tf)fclose(tf);_exit(0); }
