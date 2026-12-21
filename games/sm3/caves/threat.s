@ Spider-Man 3: mission threat meter at the original speed.
@ Patch site: 0x0209822C (was `cmp r0, #0`).
@ Threat sources (class vtable 0x02124FA0, update 0x020981D0, two in the first mission): countdown
@ [obj+0x50] -1 per step, at 0 add [obj+0x48] (5) to the threat (0x02081EE0, value at 0x02136F48)
@ and reload from [obj+0x4C] (30): one tick every 31 steps. Not interval scaled: at 60 the meter
@ filled twice as fast and the first mission failed after ~45 s instead of ~90 s.
@ Outside phase 0 return from 0x020981D0 (it pushed {r4, lr}) before the countdown, so both the
@ decrement and the tick run once per original step. Else the replaced compare, with its flags.
threat_gate:
    getph r1
    cmp   r1, #0
    popne {r4, pc}
    cmp   r0, #0
    bx    lr
    .ltorg
