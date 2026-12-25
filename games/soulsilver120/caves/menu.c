// The clock of the menus. A step of the game lasts two VBlanks of 60 Hz; at 120 Hz that is four, and the game hears of
// every second one, so nothing in it changes. What the step prepared for its end is known as soon as its logic ends:
//
//   tick   0           1           2           3           4 = 0 of the next step
//          | logic     |           |           |           |
//   shows  | last one  | 1/4       | 2/4       | 3/4       | the real one, when the original shows it
//
// Register 04FFFA80 (WideMelon 120): writing 2 asks for 120 Hz, reading gives 2 where it can be had.
#include "menu.h"
#define RATE     R32(0x04FFFA80)
#define IRQFLAGS R32(0x027E3FF8)
#define ANYVB    0x80                                        // an interrupt the game does not use: "VBlank of the display"

Data D; u16 OLDOAM[2][512], MIDOAM[2][512]; Bg OLDBG[8]; BgConfig TMPBG;

static void (*const os_wait)(u32, u32) = (void*)F_WAITIRQ;
static inline u32 irq_off(void) { u32 s, t; asm volatile("mrs %0, cpsr\n orr %1, %0, #0x80\n msr cpsr_c, %1" : "=r"(s), "=r"(t)); return s; }
static inline void irq_on(u32 s) { asm volatile("msr cpsr_c, %0" : : "r"(s)); }

// Waves of the screen (before some battles) come from a table copied one word a line by DMA. The game starts it again in each
// VBlank of its own; in the others the copy would go on past the table, so it is started again here.
static void lines_again(void)
{
    for (u32 a = 0x040000B8; a < 0x040000E0; a += 12) {
        u32 c = R32(a);
        if ((c & 0xBA000000) == 0x92000000) { R32(a) = 0; R32(a) = c; }   // on, repeats, at each HBlank
    }
}

void vblank(void)                                            // the game's VBlank interrupt, instead of it
{
    u32 t = ++D.tick;
    IRQFLAGS |= ANYVB;
    if (D.mode && (t & 1) != D.parity) { lines_again(); return; }
    IRQFLAGS |= 1;
    ((void (*)(u32))F_WAITDMA)(3);                          // MI_WaitDma
    ((void (*)(u32))F_TASKS)(R32(GSYSTEM + 0x1C));        // the VBlank tasks
    R32(GSYSTEM + 0x30)++;
    D.gvb++;
}

static void next_tick(u32 t)                                 // sleeps until tick t
{
    for (;;) {
        u32 s = irq_off(); IRQFLAGS &= ~ANYVB; irq_on(s);
        if ((s32)(D.tick - t) >= 0) return;
        os_wait(0, ANYVB);
    }
}

static int in_time(void) { u32 v = VCOUNT; return v >= 190 && v < 250; }

static void until_game_vblank(void)                          // shows what is in between until the game's next VBlank
{
    u32 v0 = D.gvb;
    while (D.gvb == v0) {
        u32 t = D.tick + 1, k = t - D.start;
        scene_swap_now();
        scene_picture();
        slide_set(k);
        if (D.have && k >= 1 && k <= 3) {
            sprites_between(k * (ONE / 4));
            next_tick(t);
            if (D.tick == t && in_time()) { sprites_put(); layers_put(k * (ONE / 4)); slide_put(); fade_put(k); curtain_put(k + 1); D.shown++; }
            else D.late++;
        } else next_tick(t);
    }
}

void begin(void)                                             // start of the main loop, before the keys are read
{
    D.logic = 1;
    D.matched = 0;
    D.have = 0;
    scene_begin();
    if (!D.mode) { fade_forget(); return; }
    sprites_keep();
    fade_keep();
    curtain_keep();
    layers_keep();
    slide_keep();
    D.have = 1;
}

void wait1(u32 clear, u32 mask)                              // the wait that makes a step last two VBlanks
{
    if (D.mode) until_game_vblank(); else os_wait(clear, mask);
}

void wait2(u32 clear, u32 mask)                              // the wait for the end of the step
{
    if (D.mode) { until_game_vblank(); if (D.touched) sprites_back(); fade_end(); }
    else os_wait(clear, mask);
    D.start = D.tick;
    layers_end();
    D.logic = 0;
}

// The gate's decision (gate.s, load.s, refresh.s). step120: the next step is one of the free overworld at 120. While the
// free overworld is there but runs at its 30 (load fallback), the display stays at 60 Hz as before.
void gate(u32 step120)
{
    u32 app = R32(APPLICATION + 0xC), f = app && R32(app + 4) == FIELDMAIN ? R32(app + 0x1C) : 0;
    u32 field = f && R32(f + 0x6C) && !R32(f + 0x10);
    if (RATE != 2 || step120 || field) {
        D.mode = 0;
        RATE = step120 ? 2 : 1;
        return;
    }
    if (!D.mode) { D.parity = D.tick & 1; D.mode = 1; }
    RATE = 2;
}
