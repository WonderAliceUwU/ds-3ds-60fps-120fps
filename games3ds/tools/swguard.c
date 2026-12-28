/* SIGSEGV/SIGBUS guard for Azahar's software renderer (used by emu3ds.py).
 *
 * The software rasterizer reads textures with no bounds check. ORAS's opening cinematic makes it
 * read far outside the emulated memory blocks and the process dies (thread "SwRenderer workers",
 * LookupTexel). This handler turns such a fault into "the load returned 0": if the faulting PC is
 * a load instruction inside the core's __text and the thread is a SwRenderer worker, the
 * destination register(s) are zeroed and the instruction is skipped. A faulting store is skipped too
 * (Dual Destinies writes pixels out of range when its first movie starts). Only pixels change;
 * emulated CPU state is never touched. Any other fault is passed on (default action: crash).
 *
 * Built by emu3ds.py on first use:  clang -O2 -shared -o out/azahar/swguard.dylib swguard.c
 */
#include <pthread.h>
#include <signal.h>
#include <stdint.h>
#include <string.h>
#include <sys/ucontext.h>

static uintptr_t g_lo, g_hi;
static volatile long g_count;
static struct sigaction g_old_segv, g_old_bus;

static void set_reg(ucontext_t *uc, int r) {
    if (r < 29) uc->uc_mcontext->__ss.__x[r] = 0;
    else if (r == 29) uc->uc_mcontext->__ss.__fp = 0;
    else if (r == 30) uc->uc_mcontext->__ss.__lr = 0;
    /* 31 = xzr: nothing */
}

static void handler(int sig, siginfo_t *si, void *ctx) {
    ucontext_t *uc = (ucontext_t *)ctx;
    uint64_t pc = uc->uc_mcontext->__ss.__pc;
    if (pc >= g_lo && pc < g_hi) {
        char name[64] = {0};
        pthread_getname_np(pthread_self(), name, sizeof name);
        uint32_t insn = *(const uint32_t *)pc;
        int is_mem = (insn & 0x0a000000) == 0x08000000;
        int is_load = is_mem && (insn & (1u << 22));
        if (is_mem && strstr(name, "SwRenderer")) {
            if (is_load && !(insn & (1u << 26))) {           /* general-purpose register load */
                set_reg(uc, insn & 31);
                if ((insn & 0x3a000000) == 0x28000000)  /* LDP: second register */
                    set_reg(uc, (insn >> 10) & 31);
            }
            uc->uc_mcontext->__ss.__pc = pc + 4;
            g_count++;
            return;
        }
    }
    sigaction(sig, sig == SIGSEGV ? &g_old_segv : &g_old_bus, NULL);  /* re-fault normally */
}

int swguard_install(uint64_t lo, uint64_t hi) {
    struct sigaction sa;
    memset(&sa, 0, sizeof sa);
    sa.sa_sigaction = handler;
    sa.sa_flags = SA_SIGINFO | SA_NODEFER;
    sigemptyset(&sa.sa_mask);
    g_lo = lo;
    g_hi = hi;
    if (sigaction(SIGSEGV, &sa, &g_old_segv) || sigaction(SIGBUS, &sa, &g_old_bus)) return -1;
    return 0;
}

long swguard_count(void) { return g_count; }

/* Stand-in for RasterizerSoftware::AddTriangle (Emu3DS.render(False)): draws nothing, but keeps the
 * triangles of the current frame, so pictures can be compared by geometry. One record = 3 vertices of
 * x/w, y/w, texture u, v. A vertex (Pica OutputVertex) is floats: pos 4, quat 4, color 4, tc0 2. */
#define TRI_MAX 200000
float swguard_tri[TRI_MAX * 12];
long swguard_ntri;
void swguard_nop(void *self, const float *a, const float *b, const float *c) {
    if (swguard_ntri >= TRI_MAX) return;
    const float *v[3] = {a, b, c};
    float *o = swguard_tri + 12 * swguard_ntri++;
    for (int i = 0; i < 3; i++) {
        float w = v[i][3] != 0 ? v[i][3] : 1;
        *o++ = v[i][0] / w; *o++ = v[i][1] / w; *o++ = v[i][12]; *o++ = v[i][13];
    }
}
