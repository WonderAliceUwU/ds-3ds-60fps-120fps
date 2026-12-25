// SpongeBob, The Yellow Avenger at 120 pictures a second: what the caves share.
typedef unsigned int u32; typedef int s32; typedef unsigned short u16; typedef short s16; typedef unsigned char u8;
typedef long long s64; typedef unsigned long long u64;
#define R32(a) (*(volatile u32*)(a))
#define R16(a) (*(volatile u16*)(a))
#define S16(a) (*(volatile s16*)(a))
#define VCOUNT R16(0x04000006)
#define ONE 4096

#define MAXENT 256
#define MAXWORDS 0x2000
#define NCAM 3
#define OUTWORDS 0xA00

typedef struct { u16 key, nring; u32 ring, ext, bytes, sum; } Ent;       // words of its own, then a list of the model's
typedef struct { u32 ptr; s32 v[12]; } Cam;
typedef struct { u32 n, nw, ncam, full; Cam cam[NCAM]; Ent e[MAXENT]; u32 w[MAXWORDS]; } Buf;

typedef struct {
    u32 hz;                  // 2: the display is at 120 Hz and the game hears of every second VBlank   (hooks.s: +0)
    volatile u32 tick;       // VBlanks at 120 Hz; the game's own ones are the even ones               (+4)
    u32 rec;                 // the 3D is written down                                                   (+8)
    union { u32 start, beat; };   // tick at which this step began; steps.c: this step counts for timers in 1/30 s (+12)
    u32 last;
    u32 cur;                 // which of the two buffers is being filled
    u32 valid;               // the other buffer, the sprites and the layers hold the last step
    u32 pend, pendn;         // words written down that wait for their model
    u32 cost;                // lines that the last picture in between took
    u32 used;                // lines of the last step up to its first picture
    u32 out;                 // write position in the output ring
    u32 oamok;
    u32 magic;
    u32 skipped, shown;      // counters for the tests
    u32 nextra;
    u32 waited;              // lines that the step waited for newer buttons
    u32 peak;                // lines of the longest of the last steps, without that wait
    u32 pending;             // new textures go to the video memory at the end of this step
    u32 side;                // what this step asks for at 04FFFA84
    s32 bg[2][50];           // the copies of the registers at the last step
} Data;
extern Data D;                                           // first word of the data: hooks.s reads it
extern Buf B[2];
extern u32 OUT[OUTWORDS];
extern u16 OLDOAM[2][512], MIDOAM[2][512];
extern u16 OLDPAL[4][256], MIDPAL[4][256];
extern u16 MATCH[MAXENT], EXTRA[MAXENT];

void halt_until_tick(u32 t);
void match_streams(void);
void match_parts(void);
int  camera_cut(void);
void send_between(s32 f);
void send_real(void);
void wait_dma(void);
u32  root(u32 x);
u32  sky(void);
void sprites_between(s32 f);
void layers_between(s32 f);
void sprites_keep(void);
void sprites_wide(u32 side);
static inline s32 lerp(s32 a, s32 b, s32 f) { return a + (((b - a) * f + ONE / 2) >> 12); }
