import json,sys
a,b=[json.load(open(x)) for x in sys.argv[1:3]]
i=0
while i<min(len(a),len(b)) and a[i][1]==b[i][1]: i+=1
print('equal states from the start',i,'of',len(a),len(b))
import difflib
sm=difflib.SequenceMatcher(None,[x[1] for x in a],[x[1] for x in b],autojunk=False)
for blk in sm.get_matching_blocks():
    if blk.size>1:
        d=[b[blk.b+k][0]-a[blk.a+k][0] for k in range(blk.size)]; print('same',blk.size,'from',a[blk.a][0],'to',a[blk.a+blk.size-1][0],'offset first/last',d[0],d[-1],'min/max',min(d),max(d))
