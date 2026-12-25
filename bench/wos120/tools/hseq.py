"""hseq.py pkl room set seed [-d]: each enemy's states in time, three versions"""
import pickle,sys
A=pickle.load(open(sys.argv[1],'rb')); r,s,i=sys.argv[2],sys.argv[3],int(sys.argv[4])
for v in sorted({q[2] for q in A if q[0]==r},key=lambda x:(x!='o',len(x),x)):
    x=A[r,s,v,i]; print('==',v,'hits',*[f"{e[0]:g}:{e[2]}" for e in x['ev'] if e[1]=='hit'],'| shots',*[f"{e[0]:g}" for e in x['ev'] if e[1]=='shot'][::1])
    E={}
    for e in x['ev']:
        if e[1]=='state': E.setdefault((e[2],e[3]),[]).append(f"{e[0]:g}:{e[5]}")
    for (a,row),q in E.items(): print('  ',hex(a),hex(row),' '.join(q)[:330])
    if '-d' in sys.argv: print('   dice',{hex(a):n for a,n in x['dice'].items()})
