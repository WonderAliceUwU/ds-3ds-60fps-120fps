import re
c=open('out/menu/calc.s').read()
i=c.index("@ r12 = list, lr = offset"); j=c.index("@ Z = the sprite")
c=c[:i]+"""@ r12 = list, on the stack = offset in the OAM (emit drops it), r0 = value, r3 = value to put back. Keeps r1, r2
emit:
    cmp r0, r3
    addeq sp, sp, #4
    bxeq lr
    push {r1, r2, r4, lr}
    ldr r4, [sp, #16]
    add r4, r4, #0x07000000
    ldr r1, [r12, #-4]
    ldr r2, =L_MAX
    cmp r1, r2
    addlt r2, r1, #1
    strlt r2, [r12, #-4]
    addlt r1, r1, r1, lsl #1
    addlt r12, r12, r1, lsl #2
    strlt r4, [r12]
    strlt r0, [r12, #4]
    strlt r3, [r12, #8]
    pop {r1, r2, r4, lr}
    add sp, sp, #4
    bx lr

"""+c[j:]
c=c.replace("    mov lr, r10\n    ldr r12, =LA\n    bl emit_r\n","    push {r10}\n    ldr r12, =LA\n    bl emit\n")
c=c.replace("    bl emit_s\n","    push {r6}\n    bl emit\n")
c=re.sub(r"(    add lr, r7, r\d+, lsl #3\n)",r"\1    push {lr}\n",c)
# after pushing the offset, stack words are 4 further on
c=c.replace("    ldr r3, [sp]\n    add lr, r7, r10, lsl #3\n    push {lr}\n","    ldr r3, [sp]\n    add lr, r7, r10, lsl #3\n    push {lr}\n")
c=c.replace("    push {lr}\n    ldr r3, [sp, #4]\n    ldr r12,","    push {lr}\n    ldr r3, [sp, #8]\n    ldr r12,")
c=c.replace("addeqs","addseq")
c=c.replace("@ ---- sprites ----\n","    .ltorg\n@ ---- sprites ----\n",1).replace("@ Z = the sprite","    .ltorg\n@ Z = the sprite",1)
p='games/black/caves/menu.s'; s=open(p).read()
if "@@CALC@@" in s: s=s.replace("@@CALC@@\n",c)
else:
    i=s.index("@ ---- before A: work out what to show ----"); j=s.index("@ ---- the library's setter:"); s=s[:i]+c+s[j:]
s=s.replace("@ ---- fades by brightness","    .ltorg\n@ ---- fades by brightness",1) if s.count(".ltorg")<4 else s
open(p,'w').write(s)
