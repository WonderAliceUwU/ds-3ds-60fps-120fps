"""Things that happen once (sounds, new objects, alarms), by caller, original against the codes: events.py STEPS SEED states...
A caller that is heard twice as often in the codes is something done in both halves of a step."""
from collections import Counter
from lib import *
F = {0x0204C8CC: "sound", 0x02000DBC: "push", 0x01FFB560: "alarm", 0x0202AF18: "new"}
n, seed = int(sys.argv[1]), int(sys.argv[2]); tot = [Counter(), Counter()]; twice = Counter()
for st in sys.argv[3:]:
    for new in (0, 1):
        m = machine(st, new); step = [0]; seen = Counter()
        def each(k, m): step[0] = k
        def hook(pc, r):
            key = (F[pc], hex(r[14]), hex(r[1]) if pc == 0x0204C8CC else "")
            tot[new][key] += 1; seen[key + (step[0],)] += 1
        play(m, new, chance(seed, n + 60) if seed else script(f"_*{n + 60}"), n, each, tuple(F), hook)
        for k, v in seen.items(): twice[k[:3] + (new,)] += v > 1
for k in sorted(set(tot[0]) | set(tot[1])):
    a, b = tot[0][k], tot[1][k]
    if b > 1.4 * a + 2 or a > 1.4 * b + 2 or twice[k + (1,)] > twice[k + (0,)] + 1: print("LOOK", *k, "times", a, b, "twice in a step", twice[k + (0,)], twice[k + (1,)])
print("callers", len(set(tot[0]) | set(tot[1])), "events", sum(tot[0].values()), sum(tot[1].values()))
