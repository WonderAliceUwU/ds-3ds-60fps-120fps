import sys,ast
L=[ast.literal_eval(x) for x in open(sys.argv[1]).read().split('\n')[1:] if x]; seen={}
for t,q in L:
    for z in q:
        s=seen.setdefault(z[0],[z[1],t,{}]); s[2].setdefault(z[2],t)
for i,(ty,b,st) in seen.items(): print('type',ty,'born',b,{k:round(v-b,3) for k,v in st.items()})
print('end',L[-1][0])
