import sys; sys.argv=['x']+sys.argv[1:]; exec(open('out/pix.py').read().split("for N in")[0])
N=sys.argv[1]; o,x=two(N); c=lambda f,g:int((f!=g).sum()); X0,Y0,X1,Y1=map(int,sys.argv[3].split(','))
v=[min((c(f,g),i,j) for j,g in enumerate(o)) for i,f in enumerate(x)]
par=min((0,1),key=lambda p:sum(q[0] for q in v[p::2])); q=int(sys.argv[2]); i0=par+2*q; j0=v[i0][2]; n=int(sys.argv[4])
im=lambda p:np.stack([p>>16&255,p>>8&255,p&255],-1).astype('u1')[Y0:Y1,X0:X1]
print('whole at column 0; pairs',v[i0],'match cols',[v[i0+2*k][2]-j0 for k in range(n//2)])
A=[im(o[j0+k//2]) if k%2==0 else im(o[j0+k//2])//3 for k in range(n)]; B=[im(x[i0+k]) for k in range(n)]
W=8; r=[]
for s in range(0,n,W): r+= [np.hstack(A[s:s+W]),np.hstack(B[s:s+W])]
I=Image.fromarray(np.vstack(r)); I.resize((I.width*2,I.height*2),0).save('out/usm/seq.png')
