p='games/usm120/notes/host_scenes.py'; s=open(p).read()
def r(a,b):
    global s
    assert a in s,a; s=s.replace(a,b)
r('''  memory   words that differ in the game's heap (0x02160000-0x023C0000) at the same step, the best of a few steps in a
           row (a dump may fall in the middle of a step): 0 = the logic is the original's, bit by bit
''','')
r('For each scene:  steps','(The memory is compared by same_state.py.) For each scene:  steps')
r('def host(name, secs, *args, codes=None, arm9="1"):','def host(name, secs, *args, codes=None, arm9="1", refresh=None):')
r('env = dict(os.environ, REFRESH="0" if codes else "1",','env = dict(os.environ, REFRESH=refresh or ("0" if codes else "1"),')
r('    dumps = list(range(150, 162))\n','')
r('"--gkeys", keys, "--gdump", ",".join(map(str, dumps)),\n                    "--watch",','"--gkeys", keys, "--watch",')
r('STEPS, "--raw", raw, "--raw0", str(t0), "--raw1", str(t1), codes','STEPS,\n                    "--raw", raw, "--raw0", str(t0), "--raw1", str(t1), codes')
a=s.index('        heap = {}\n'); b=s.index('        rgb = np.stack'); s=s[:a]+s[b:]
r('stats(text), heap, rgb)','stats(text), rgb)')
r('(so, io, ho, o), (sx, ix, hx, x)','(so, io, o), (sx, ix, x)')
a=s.index('    mem = min('); b=s.index('\n',a)+1; s=s[:a]+s[b:]
r('{ix[2]} % | {mem} | "','{ix[2]} % | "'); r('At 120 Hz | Memory | Whole','At 120 Hz | Whole'); r('|---|---|---|---|---|---|---|','|---|---|---|---|---|---|')
open(p,'w').write(s)
