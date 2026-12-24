# from power-on with the codes, through the menus into a race: display rate each second
import sys; sys.path[:0]=["games/mkds120/notes"]
from scenes import *
S="<temp>"
K={"gp":MENU+", 23 A .1, 25 A .1, 30 A .1, 33 A .1, 47 A 6, 55 START .1, 58 DOWN .1, 59 DOWN .1, 60 A .1, 62 A .1, 64 A .1",
   "battle":", ".join(["8 START .1","10 A .1","13 DOWN .1","13.5 DOWN .1","14 DOWN .1"]+[f"{16+3*i} A .1" for i in range(12)]),
   "demo":""}
def go(k):
    sh={"gp":"34,38,42,46,50,56.5,59.5,61,63,66,69","battle":"44,46,48,50,52,54,56,60","demo":"20,30,40,50,60,69"}[k]
    t=host("120",70,"--save",SAVE,"--shot",sh,"--out",S+"hz_"+k,k=K[k] or "69 L .1",env={"REP":"1"}); return k,re.findall(r"t +([\d.]+) .*change ([\d.]+), at 120 Hz (\d+)",t)
for k,r in each(go,K,3):
    print(k," ".join(f"{float(t):.0f}:{float(a):.0f}{'*' if h=='100' else ('/'+h if h!='0' else '')}" for t,a,h in r))
    subprocess.run([sys.executable,S+"sheet.py",S+f"hz_{k}.png"]+sorted(__import__('glob').glob(S+f"hz_{k}_*.ppm")))
