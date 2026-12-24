"""wide.py state keys secs times... : the upper screen with the emulator's widescreen (342 = 16:9), OpenGL"""
import subprocess,os,sys,numpy as np
from PIL import Image
S=os.path.dirname(os.path.abspath(__file__))+"/"; st,keys,sec=sys.argv[1:4]; T=[float(x) for x in sys.argv[4:]]; W=342; out=[]
f=f"{S}o/wide_{st}.raw"
r=subprocess.run([S+"gl/b2/host",S+"repo/roms/Code Lyoko.nds","--secs",sec,"--state-in",f"{S}st/{st}.mln","--keys",keys,"--codes",S+"repo/games/lyoko120/codes.txt","--fullout",f,"--full",f"{T[0]}:{T[0]+.02}"],env=dict(os.environ,REFRESH="0",ARM9X="0",TH2D="1",VIEWW=str(W)),capture_output=True,text=True)
a=np.fromfile(f,"<u4").reshape(-1,386,W); os.remove(f); a=a[0]; Image.fromarray(np.stack([a>>16&255,a>>8&255,a&255],-1).astype("u1")).save(f"{S}o/wide_{st}.png"); print(st,r.stdout.splitlines()[-1][:80],r.stderr[:200])
