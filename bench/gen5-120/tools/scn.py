from ab import tap,touch
SC2=dict(
 map=("mapk",tap("A",300)+[("UP",None,40),("LEFT",None,60),("UP+RIGHT",None,60),(0,None,30)]+touch(180,180,120)+[("LEFT",None,50),("DOWN",None,50)]+tap("A",60)+touch(180,180,90)+tap("B",150)),
 box=("pcm",tap("A",280)+tap("DOWN",20)+tap("RIGHT",20)+[("DOWN",None,40),(0,None,20)]+tap("R",70)+tap("R",70)+tap("L",70)+touch(40,180,90)+tap("DOWN",30)+tap("A",70)+tap("B",60)+tap("B",90)),
 name=("mov1",tap("DOWN",20)+tap("DOWN",20)+tap("A",320)+tap("RIGHT",20)+tap("A",30)+[("RIGHT",None,60),("DOWN",None,30)]+tap("A",30)+touch(35,180,70)+touch(60,180,70)+tap("B",30)+tap("START",30)+tap("A",250)),
 shop=("shopk",tap("A",150)+tap("DOWN",20)+[("DOWN",None,90),(0,None,20)]+tap("A",70)+[("UP",None,40),(0,None,20)]+tap("B",60)+tap("UP",30)+tap("B",120)),
 entry=("dexk",tap("A",220)+tap("DOWN",150)+tap("RIGHT",150)+tap("RIGHT",150)+tap("A",90)+tap("RIGHT",150)+tap("B",150)+tap("B",100)),
)
