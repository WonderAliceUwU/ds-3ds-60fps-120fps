p='games/usm/caves/frame.s'; s=open(p).read()
for f in ('COST','USED'):
    a='    movlt r1, r2\n    str   r1, [r4, #%s - DATA]'%f
    assert s.count(a)==1
    s=s.replace(a,'    movlt r1, r2\n    cmp   r1, #WORST\n    movgt r1, #WORST            @ a load: forget it in a second or two\n    str   r1, [r4, #%s - DATA]'%f)
open(p,'w').write(s)
p='games/usm/caves/data.s'; s=open(p).read()
s=s.replace(".equ SPARE, ",".equ WORST,    240\n.equ SPARE, ")
open(p,'w').write(s)
p='out/lat.py'; s=open(p).read()
s=s.replace("'web(Y)':(","'touch':('suburb','','@220,160:.2'),'web(Y)':(")
s=s.replace('f"{p:.4f}{key}"','(f"{p:.4f}{key}" if key[0]==":" else f"{p:.4f}:{0x80000000|int(key[1:].split(chr(44))[0])<<8|int(key.split(chr(44))[1].split(chr(58))[0]):X}:.2")')
open(p,'w').write(s)
