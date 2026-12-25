/* "Who writes this address?" on the stock Azahar core (no debug build needed). Used by pagewatch.py.
 *
 * The host page of a watched guest address is made read-only. The JIT's store then faults; the handler
 * records it if it hits the watched range, performs the store itself (page opened for
 * a moment) and skips the instruction. */
#include <mach/mach.h>
#include <pthread.h>
#include <signal.h>
#include <stdint.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/ucontext.h>

#define PG 0x4000ull
typedef struct { uint64_t addr, value, pc, size; uint32_t guest[16]; } Hit;
static Hit g_hits[1 << 16];
static volatile int g_n, g_unknown; static uint32_t g_uinsn;
static uint64_t g_lo, g_hi, g_page;
static struct sigaction g_old[2];

static void handler(int sig, siginfo_t *si, void *ctx) {
    ucontext_t *uc = ctx;
    uint64_t a = (uint64_t)si->si_addr;
    if (g_page && a >= g_page && a < g_page + PG) {
        uint64_t pc = uc->uc_mcontext->__ss.__pc;
        uint32_t in = *(uint32_t *)pc;
        int size = 0; uint64_t v[2] = {0, 0};
        int rt = in & 31, sz = in >> 30;
        int st = (in & 0x3B000000) == 0x39000000 || (in & 0x3B000000) == 0x38000000;
        int opc = (in >> 22) & 3;
        if (st && !(in & (1u << 26)) && opc == 0) {
            size = 1 << sz;
            v[0] = rt < 29 ? uc->uc_mcontext->__ss.__x[rt] : rt == 29 ? uc->uc_mcontext->__ss.__fp
                 : rt == 30 ? uc->uc_mcontext->__ss.__lr : 0;
        } else if (st && (in & (1u << 26)) && (opc == 0 || opc == 2)) {
            size = opc == 2 ? 16 : 1 << sz;
            memcpy(v, &uc->uc_mcontext->__ns.__v[rt], 16);
        }
        mprotect((void *)g_page, PG, PROT_READ | PROT_WRITE);
        if (size) {
            memcpy((void *)a, v, size);
            uc->uc_mcontext->__ss.__pc = pc + 4;
            if (a < g_hi && a + size > g_lo && g_n < (1 << 16)) {
                Hit *h = &g_hits[g_n++];
                h->addr = a; h->value = v[0]; h->pc = pc; h->size = size;
                uint64_t js = uc->uc_mcontext->__ss.__x[28];
                memcpy(h->guest, (void *)js, sizeof h->guest);
            }
            mprotect((void *)g_page, PG, PROT_READ);
        } else if ((in & 0xBFA07C00) == 0x88A07C00) {      /* CAS (guest strex): done here */
            int rs = in >> 16 & 31, sf = in >> 30 & 1; uint64_t *x = uc->uc_mcontext->__ss.__x, nw = rt == 31 ? 0 : x[rt];
            if (sf) { uint64_t old = rs < 29 ? x[rs] : 0; __atomic_compare_exchange_n((uint64_t *)a, &old, nw, 0, 5, 5); if (rs < 29) x[rs] = old; }
            else { uint32_t old = rs < 29 ? (uint32_t)x[rs] : 0; __atomic_compare_exchange_n((uint32_t *)a, &old, (uint32_t)nw, 0, 5, 5); if (rs < 29) x[rs] = old; }
            uc->uc_mcontext->__ss.__pc = pc + 4;
            mprotect((void *)g_page, PG, PROT_READ);
        } else { g_unknown++; g_uinsn = in; }       /* not a plain store: page stays open until the next arm */
        return;
    }
    sigaction(sig, &g_old[sig == SIGBUS], NULL);
}
int pw_install(void) {
    struct sigaction sa; memset(&sa, 0, sizeof sa);
    sa.sa_sigaction = handler; sa.sa_flags = SA_SIGINFO | SA_NODEFER; sigemptyset(&sa.sa_mask);
    return sigaction(SIGSEGV, &sa, &g_old[0]) | sigaction(SIGBUS, &sa, &g_old[1]);
}
void pw_watch(uint64_t host, uint64_t size) { g_lo = host; g_hi = host + size; g_page = host & ~(PG - 1); }
int pw_arm(void) {
    /* dynarmic catches bad accesses through a Mach exception port and aborts on ours: hand them back to signals */
    mach_port_t th = mach_thread_self();
    thread_set_exception_ports(th, EXC_MASK_BAD_ACCESS, MACH_PORT_NULL, EXCEPTION_DEFAULT, THREAD_STATE_NONE);
    task_set_exception_ports(mach_task_self(), EXC_MASK_BAD_ACCESS, MACH_PORT_NULL, EXCEPTION_DEFAULT, THREAD_STATE_NONE);
    mach_port_deallocate(mach_task_self(), th);
    return mprotect((void *)g_page, PG, PROT_READ); }
void pw_off(void) { if (g_page) mprotect((void *)g_page, PG, PROT_READ | PROT_WRITE); g_page = 0; }
int pw_hits(Hit *out, int max) { int n = g_n < max ? g_n : max; memcpy(out, g_hits, n * sizeof(Hit)); g_n = 0; return n; }
int pw_unknown(void) { return g_unknown; }
uint32_t pw_uinsn(void) { return g_uinsn; }
