from ab import *
from PIL import Image
# name: (start state, sequence). Times in steps of the game
X=tap("X",60)
SC=dict(
 party=("field",X+touch(190//2,40,150)+tap("DOWN",20)+tap("RIGHT",20)+tap("A",40)+tap("A",180)+tap("DOWN",90)+tap("RIGHT",60)+tap("B",150)+tap("B",120)),
 bag=("field",X+touch(60,95,150)+tap("DOWN",20)+tap("DOWN",20)+[("DOWN",None,60)]+tap("RIGHT",50)+tap("RIGHT",50)+tap("LEFT",50)+tap("A",50)+tap("B",30)+tap("B",120)),
 dex=("field",X+touch(190,45,200)+tap("DOWN",20)+tap("A",150)+[("DOWN",None,90)]+tap("A",150)+tap("B",120)+tap("B",120)),
 card=("field",X+touch(190,95,200)+tap("A",90)+tap("A",90)+tap("B",150)),
 save=("field",X+touch(60,140,120)+tap("B",60)+tap("B",60)),
 main=("menu",tap("DOWN",20)*4+tap("UP",20)*3),
 opt=("field",X+touch(190,140,150)+tap("DOWN",20)+tap("DOWN",20)+tap("RIGHT",20)+tap("B",120)),
)
from scn import SC2
SC.update(SC2)
SC["pre"]=("prebat",[("LEFT",None,60),(0,None,700)]+touch(128,80,60)+touch(60,40,400))
if __name__=="__main__":
    n=sys.argv[1]; st,seq=SC[n]; m,a=run(st,seq)
    sheet(a[::max(1,len(a)//36)],"tour_%s.png"%n,12)
