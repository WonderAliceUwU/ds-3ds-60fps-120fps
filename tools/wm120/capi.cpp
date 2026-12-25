// The core as a library for Python (wm.py): frames, keys, memory, states, codes, and hooks on code and memory.
#include "NDS.h"
#include "NDSCart.h"
#include "GPU.h"
#include "SPU.h"
#include "Args.h"
#include "Savestate.h"
#include "Platform.h"
#include "ARCodeFile.h"
#include "GPU3D_Soft.h"
#include <cstdarg>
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
using namespace melonDS;
static int gRefresh=1,gArm9=1;
namespace melonDS::Platform {
u32 RequestedDisplayRefresh(){return gRefresh;} static u32 Now=1; void SetDisplayRefresh(u32 r){Now=r;} u32 RequestedARM9Speed(u32 r){int x=gArm9;return x?x:r==2?4:2;} bool Wants2DThread(){return 0;}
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

#include <deque>
static std::vector<u8> gBits; static u32 gLo[16],gHi[16]; static int gKinds[16],gNR=0;
struct Ev{u32 pc,lr,addr,val,kind,line,sp,r[4];}; static std::vector<Ev> gEv; static size_t gMax=4000000;
typedef void(*Cb)(u32 pc,u32*regs); static Cb gCb=nullptr;
namespace melonDS{ bool HookOn=false,MemOn=false;
void HookExec(ARMv5*c,u32 pc){ if((pc>>24)>2)return; u32 i=(pc&0x03FFFFFF)>>1; if((pc>>24)==1){i=0x02000000/2-0x8000+((pc&0x7FFF)>>1);} if(!(gBits[i>>3]>>(i&7)&1))return;
 if(gCb){gCb(pc,c->R);} if(gEv.size()<gMax)gEv.push_back({pc,c->R[14],0,0,0,c->NDS.GPU.VCount,c->R[13],{c->R[0],c->R[1],c->R[2],c->R[3]}});}
void HookMem(ARMv5*c,u32 a,u32 v,int k){for(int i=0;i<gNR;i++)if(a>=gLo[i]&&a<gHi[i]&&((k&16)?gKinds[i]&2:gKinds[i]&1)){ if(gEv.size()<gMax)gEv.push_back({c->R[15]-((c->CPSR&0x20)?4u:8u),c->R[14],a,v,(u32)k,c->NDS.GPU.VCount,c->R[13],{c->R[0],c->R[1],c->R[2],c->R[3]}});return;}}
}
struct M{std::unique_ptr<NDS> n;std::vector<s16> snd;};
#define X extern "C" __attribute__((visibility("default")))
X M* wm_new(const char*rom,const char*sav){auto*m=new M; std::ifstream f(rom,std::ios::binary); std::vector<u8> d((std::istreambuf_iterator<char>(f)),{}); NDSArgs a; a.JIT=std::nullopt; m->n=std::make_unique<NDS>(std::move(a),nullptr); NDSCart::NDSCartArgs ca; if(sav&&*sav){std::ifstream s(sav,std::ios::binary);std::vector<u8> q((std::istreambuf_iterator<char>(s)),{});ca.SRAMLength=q.size();ca.SRAM=std::make_unique<u8[]>(q.size());memcpy(ca.SRAM.get(),q.data(),q.size());}
 m->n->SetNDSCart(NDSCart::ParseROM(d.data(),d.size(),nullptr,std::move(ca))); gBits.assign(0x02000000/8*1+0x400000,0); m->n->Reset(); m->n->SetupDirectBoot("game.nds"); m->n->Start(); return m;}
X void wm_cfg(int refresh,int arm9){gRefresh=refresh;gArm9=arm9;}
namespace melonDS{extern int gKeyLine;extern unsigned gKeyNext;}
X void wm_keyat(int line,u32 keys){melonDS::gKeyNext=keys;melonDS::gKeyLine=line;}
X int wm_frame(M*m,u32 keys,int tx,int ty){ if(tx>=0)m->n->TouchScreen(tx,ty);else m->n->ReleaseScreen(); m->n->SetKeyMask(0xFFF&~keys); m->n->RunFrame(); s16 b[8192];int k;while((k=m->n->SPU.ReadOutput(b,4096))>0)m->snd.insert(m->snd.end(),b,b+2*k); return Platform::Now;}
// buttons and stylus from now on, in the middle of a picture too (from a hook)
X void wm_keys(M*m,u32 keys,int tx,int ty){ if(tx>=0)m->n->TouchScreen(tx,ty);else m->n->ReleaseScreen(); m->n->SetKeyMask(0xFFF&~keys);}
X u32* wm_fb(M*m,int s){int f=m->n->GPU.FrontBuffer;return (u32*)m->n->GPU.Framebuffer[f][s].get();}
X u8* wm_ram(M*m){return m->n->MainRAM;} X u8* wm_dtcm(M*m){return m->n->ARM9.DTCM;} X u8* wm_itcm(M*m){return m->n->ARM9.ITCM;}
X u8* wm_vram(M*m,int b){return m->n->GPU.VRAM[b];} X u8* wm_oam(M*m){return m->n->GPU.OAM;} X u8* wm_pal(M*m){return m->n->GPU.Palette;}
X u32 wm_r32(M*m,u32 a){return m->n->ARM9Read32(a);} X u32 wm_r16(M*m,u32 a){return m->n->ARM9Read16(a);} X void wm_w32(M*m,u32 a,u32 v){m->n->ARM9Write32(a,v);}
X u32* wm_regs(M*m){return m->n->ARM9.R;} X u32 wm_lag(M*m){return m->n->NumLagFrames;}
X long wm_snd(M*m,s16**p){*p=m->snd.data();return (long)m->snd.size()/2;} X void wm_sndclr(M*m){m->snd.clear();}
X long wm_save(M*m,const char*p){Savestate st;m->n->DoSavestate(&st);st.Finish();FILE*g=fopen(p,"wb");fwrite(st.Buffer(),1,st.Length(),g);fclose(g);return st.Length();}
X int wm_load(M*m,const char*p){std::ifstream q(p,std::ios::binary);std::vector<u8> d((std::istreambuf_iterator<char>(q)),{});Savestate st(d.data(),(u32)d.size(),false);return m->n->DoSavestate(&st);}
X void wm_codes(M*m,const u32*w,int n){m->n->AREngine.Cheats.clear();if(!n)return;ARCode c{};c.Enabled=true;for(int i=0;i<n;i++)c.Code.push_back(w[i]);m->n->AREngine.Cheats.push_back(c);}
X void wm_exec(u32 a,int on){u32 i=(a>>24)==1?0x02000000/2-0x8000+((a&0x7FFF)>>1):(a&0x03FFFFFF)>>1; if(on)gBits[i>>3]|=1<<(i&7);else gBits[i>>3]&=~(1<<(i&7)); HookOn=true;}
X void wm_exec_off(){std::fill(gBits.begin(),gBits.end(),0);HookOn=false;gCb=nullptr;} X void wm_cb(Cb c){gCb=c;}
X void wm_mem(u32 lo,u32 hi,int kinds){gLo[gNR]=lo;gHi[gNR]=hi;gKinds[gNR]=kinds;gNR++;MemOn=true;} X void wm_mem_off(){gNR=0;MemOn=false;}
X long wm_events(Ev**p){*p=gEv.data();return gEv.size();} X void wm_evclr(){gEv.clear();}
// places of the picture about to be drawn: per engine DISPCNT, 4 BGCNT, 4 x, 4 y, 2 refx, 2 refy (17 words)
X void wm_regs2d(M*m,s32*o){ GPU2D::Unit*u[2]={&m->n->GPU.GPU2D_A,&m->n->GPU.GPU2D_B}; for(auto*g:u){*o++=g->DispCnt;for(int i=0;i<4;i++)*o++=g->BGCnt[i];for(int i=0;i<4;i++)*o++=g->BGXPos[i];for(int i=0;i<4;i++)*o++=g->BGYPos[i];for(int i=0;i<2;i++)*o++=g->BGXRef[i];for(int i=0;i<2;i++)*o++=g->BGYRef[i];} *o=m->n->PowerControl9; }
// a game drawn wide (register 0x04FFFA84): room for w pixels on these screens (1 top, 2 bottom). From here on the sides are drawn; the 3D in them is only seen with glhost
struct WideSoft:melonDS::SoftRenderer{bool ShowsWide2D() const noexcept override{return true;}};
X void wm_wide(M*m,int w,int screens){auto&g=m->n->GPU; if(!g.GPU3D.GetCurrentRenderer().ShowsWide2D())m->n->SetRenderer3D(std::make_unique<WideSoft>()); g.SetWideRoom(w,screens); g.GPU3D.SetViewWidth(screens?w:256);}
// the strips of a screen: 192 lines of 256, each beginning with the strip; right: 0 the left one, 1 the right one
X u32* wm_side(M*m,int s,int right){auto&g=m->n->GPU; return (u32*)g.SideFramebuffer[g.FrontBuffer][s].get()+right*256*192;}
X u32 wm_wide2d(M*m){return m->n->GPU.Wide2D;}
// width of the 3D view, for the emulator's widescreen
X void wm_view(M*m,int w){m->n->GPU.GPU3D.SetViewWidth(w);}
X int wm_polys(M*m,s32*o,int max){ auto&g=m->n->GPU.GPU3D; int n=0; for(u32 i=0;i<g.RenderNumPolygons&&n<max;i++){auto*p=g.RenderPolygonRAM[i]; s64 x=0,y=0; for(u32 v=0;v<p->NumVertices;v++){x+=p->Vertices[v]->HiresPosition[0];y+=p->Vertices[v]->HiresPosition[1];} *o++=p->TexParam;*o++=p->TexPalette;*o++=p->NumVertices;*o++=(s32)(x*16/p->NumVertices);*o++=(s32)(y*16/p->NumVertices);n++;} return n; }
X void wm_bulk(M*m,u32 a,u16*o,int n){for(int i=0;i<n;i++)o[i]=m->n->ARM9Read16(a+2*i);}
