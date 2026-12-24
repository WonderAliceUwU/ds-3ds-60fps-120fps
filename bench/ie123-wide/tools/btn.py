# btn.py game state mode(old|new) : what one tap does, tap by tap from the same moment. Points are seen places, in guest px of the picture
import sys,os
g,si,mode=sys.argv[1:4]; sys.argv=['x','-*1','999999','btn'+g+mode,si]
src=open('out/wide/duo.py').read(); i=src.index("src=src.replace(\"if si"); exec("src=open('out/wide/cold.py').read()\n"+src[i:src.index("def on(")])
sys.path.insert(0,'out/wide'); import ov; (None if os.environ.get('NATIVE') else ov.overlay(e))
MG,MN=(0x15646F20,0x8655B14) if g=='1' else (0x156557C0,0x85B2D7C)
w=f'out/wide/sv_cold{os.environ["SV"]}'
def disp(x,y): return (200+(x-160)*.9375-40, y*.9375-240)
def sig():
    m=e.read(MG+0x2C); return (e.read(MN), hex(e.read(m)) if m else None, e.read(MN+0x24)&0xff)
def tap(st,x,y,wait=46):
    e.load_state(w+st); e.touch=None
    for n in range(20):
        e.step(None)
        try: sig(); break
        except ValueError: pass
    for _ in range(8): e.touch=disp(x,y); e.step(None)
    for _ in range(wait): e.touch=None; e.step(None)
    e.screenshot(w+'/p.png'); from PIL import Image; import zlib
    im=Image.open(w+'/p.png').convert('RGB'); h=im.height; low=zlib.crc32(im.crop((im.width//4,h*3//4,im.width*3//4,h)).resize((40,20)).quantize(8).tobytes())&0xffff
    try: return sig()+(hex(low),)
    except ValueError: return ('other module',None,hex(low))
for _ in range(20): e.touch=None; e.step(None)
e.save_state(w+'/f.st'); f0=tap('/f.st',160,235)
for _ in range(1): pass
e.load_state(w+'/f.st')
for _ in range(5): e.step(None)
for k in ['X']*6+[None]*80: e.touch=None; e.step(k)
e.save_state(w+'/m.st'); print('menu',sig())
s=0 if mode=='old' else 160/3
if not os.environ.get('ROWS'):
  print('BAG', 'nothing =',f0)
  Y=18 if g=='1' else 26
  for x in (270,276,279,281,286,289,296,311,313,319): print('  x',x,tap('/f.st',x+s,Y)[:2])
  for y in (1,8,30,36,44,47): print('  y',y,tap('/f.st',296+s,y)[:2])
  if mode=='new': print('  old place',[tap('/f.st',x,Y)[0] for x in (284,296,310,325)],'left edge of the picture',tap('/f.st',-50,Y)[0])
print('MENU nothing =',tap('/m.st',220,120))
rows=[21,40,60,80,100,120,140] if g=='2' else [26,40,60,80,100,120,140]
if os.environ.get('ROWS'): rows=[int(v) for v in os.environ['ROWS'].split(',')]
for y in rows:
    print('  y',y,'middle',tap('/m.st',60-s,y),'left/right edges',[(x,tap('/m.st',x-s,y)[1:]) for x in (12,118)])
if 140 in rows: print('  close mark',[(x,tap('/m.st',x-s,21)[0]) for x in (88,96,104,112)])
if 140 in rows and mode=='new': print('  old place (right part)',[(x,tap('/m.st',x,60)) for x in (100,115)])
