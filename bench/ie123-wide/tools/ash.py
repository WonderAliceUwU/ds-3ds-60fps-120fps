# ash.py "k:wait,..." : keys (gamepad), tapTOPxY / tapB (display id) and captures of both displays -> v.png
import subprocess,sys,time
from PIL import Image
import io,re
A='out/wide/a.sh'; T='4619827259835644672'
def sh(c): return subprocess.run([A,'shell',c],capture_output=True,text=True).stdout
B=re.search(r'Display (\d+) \(Virtual',sh('dumpsys SurfaceFlinger --display-id')); B=B and B.group(1)
D=re.findall(r'mDisplayId=(\d+)',sh('dumpsys display')); D=sorted({int(x) for x in D}); D2=D[-1]
def cap(d):
    r=subprocess.run([A,'exec-out',f'screencap -d {d} -p'],capture_output=True).stdout
    try: return Image.open(io.BytesIO(r[r.find(b'\x89PNG'):])).convert('RGB')
    except Exception as e: return Image.new('RGB',(64,64),(90,0,90))
out=[]
for s in sys.argv[1].split(','):
    k,_,w=s.partition(':'); m=re.match(r'(tap|bot)(\d+)x(\d+)',k)
    if m: sh(f'input -d {0 if m[1]=="tap" else D2} swipe {m[2]} {m[3]} {m[2]} {m[3]} 120')
    elif k!='-':
        q=re.match(r'(\w+)\*(\d+)',k); sh(f'input gamepad keyevent --duration {q[2] if q else 120} KEYCODE_{q[1] if q else k}')
    time.sleep(float(w or 1)); out.append((cap(T),cap(B)))
W=480; n=len(out); c=min(n,4); o=Image.new('RGB',(W*c,(270+300)*((n+3)//4)))
for i,(a,b) in enumerate(out):
    x,y=W*(i%4),570*(i//4); o.paste(a.resize((W,270)),(x,y)); o.paste(b.resize((330,287)),(x+75,y+275))
o.save(sys.argv[2] if len(sys.argv)>2 else 'out/wide/v.png'); print('displays',D,B)
