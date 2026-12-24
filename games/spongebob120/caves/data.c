// Memory of the caves. Not cleared by anyone: step() clears D, the rest is written before it is read.
#include "sb.h"
#define BSS __attribute__((section(".buffers"), aligned(4)))
BSS Buf B[2];
BSS u32 OUT[OUTWORDS];
BSS u16 OLDOAM[2][512], MIDOAM[2][512];
BSS u16 OLDPAL[4][256], MIDPAL[4][256];
BSS u16 MATCH[MAXENT], EXTRA[MAXENT];
