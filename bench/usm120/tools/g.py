"""g.py NAME SECS KEYS SHOTS [in=] [out=] [codes=] [watch=] [r=1] [a=1] [save=1]"""
import sys,subprocess,os,glob
from PIL import Image,ImageDraw
R="<repo>"
HOST="<repo>/out/wm120/host"
def host(name,secs,keys="",shots="",**o):
    d=R+"/out/usm/"
    c=[HOST,R+"/roms/Ultimate Spiderman.nds","--secs",str(secs),"--out",d+name]
    if keys:c+=["--keys",keys]
    if shots:c+=["--shot",shots]
    if o.get("save","1")=="1":c+=["--save",d+"w.sav"]
    if "in" in o:c+=["--state-in",d+o["in"]+".mln"]
    if "out" in o:c+=["--state-out",d+o["out"]+".mln"]
    if "codes" in o:c+=["--codes",o["codes"]]
    if "watch" in o:c+=["--watch",o["watch"]]
    if "dump" in o:c+=["--dump",o["dump"]]
    for f in glob.glob(d+name+"_*.ppm"):os.remove(f)
    t=subprocess.run(c,env=dict(os.environ,REFRESH=o.get("r","1"),ARM9X=o.get("a","1"),REP=str(o.get("rep",secs))),capture_output=True,text=True)
    fs=sorted(glob.glob(d+name+"_*.ppm"))
    if fs:
        n=len(fs);cc=min(8,n);r=(n+cc-1)//cc;S=Image.new("RGB",(cc*192,r*300))
        for i,f in enumerate(fs):
            S.paste(Image.open(f).resize((192,288)),(i%cc*192,i//cc*300+12));ImageDraw.Draw(S).text((i%cc*192+2,i//cc*300),f.split("_")[-1][:-4],fill="white");os.remove(f)
        S.save(d+name+".png")
    return t.stdout+t.stderr
if __name__=="__main__":
    p=[a for a in sys.argv[1:] if "=" not in a];o=dict(a.split("=",1) for a in sys.argv[1:] if "=" in a)
    print("\n".join(l for l in host(*p,**o).splitlines() if not l.startswith("W"))[-900:])
