import os
W,S=os.environ['W'],os.environ['S']
s=open(W+"/tools/host/host.cpp").read()
anchor="  for(auto x:w)printf("
assert s.count(anchor)==1
add=r'''  { static const double pct=atof(getenv("PCT")?getenv("PCT"):"-1"); static int pn=0; if(pct>=0&&t>=pct&&pn<Env("PCN",6)){pn++;for(int k=0;k<2;k++){ARM&A=k?(ARM&)nds->ARM7:(ARM&)nds->ARM9;printf("PC%d %.3f cpsr %08X halted %d",k?7:9,t,A.CPSR,(int)A.Halted);for(int i=0;i<16;i++)printf(" %08X",A.R[i]);puts("");} {FILE*g=fopen("work/itcm.bin","wb");fwrite(nds->ARM9.ITCM,1,0x8000,g);fclose(g);} ARM&A=(ARM&)nds->ARM9; printf("BANK svc %08X %08X %08X abt %08X %08X %08X irq %08X %08X %08X\n",A.R_SVC[0],A.R_SVC[1],A.R_SVC[2],A.R_ABT[0],A.R_ABT[1],A.R_ABT[2],A.R_IRQ[0],A.R_IRQ[1],A.R_IRQ[2]); u32 sp=A.R_ABT[0]&~3; for(int i=-16;i<96;i++){if(i%8==0)printf("\nSTK %08X:",sp+i*4);printf(" %08X",*(u32*)&nds->ARM9.DTCM[(sp+i*4)&0x3FFC]);}puts("");}
    static std::vector<u8> cv; static const u32 c0=0x3D6000,c1=0x3E0000; const u8*mr=nds->MainRAM; if(cv.empty()){cv.assign(mr+c0,mr+c1);u32 nz=0,f=0,l=0;for(u32 i=c0;i<c1;i++)if(mr[i]){if(!nz)f=i;l=i;nz++;}printf("CAVE start: %u nonzero, %08X-%08X\n",nz,0x2000000+f,0x2000000+l);}
    else if(memcmp(cv.data(),mr+c0,c1-c0)){u32 f=0,l=0,n=0;for(u32 i=c0;i<c1;i++)if(mr[i]!=cv[i-c0]){if(!n)f=i;l=i;n++;}printf("CAVE %.3f: %u bytes changed, %08X-%08X\n",t,n,0x2000000+f,0x2000000+l);cv.assign(mr+c0,mr+c1);} }
'''
open(S+"/hb/host.cpp","w").write(s.replace(anchor,add+anchor))
p=S+"/hb/host.cpp"; s=open(p).read(); a=' if(o.count("--state-out")){'; assert s.count(a)==1
s=s.replace(a,' if(o.count("--sram-out")){FILE*g=fopen(o["--sram-out"].c_str(),"wb");u32 n=nds->GetNDSSaveLength();printf("sram %u\\n",n);fwrite(nds->GetNDSSave(),1,n,g);fclose(g);}\n'+a); open(p,'w').write(s)
p=S+"/hb/host.cpp"; s=open(p).read(); a="nds->RunFrame();"; assert s.count(a)==1
s=s.replace(a,'''{static const bool vf=Env("VFIX",0);u32*I=(u32*)nds->ARM9.ITCM;if(vf&&I[0x17B0/4]==0xEBFFFA6D){static const u32 w[5]={0xE52DE004,0xEBFFE098,0xE3560017,0x83A06000,0xE49DF004};memcpy(I+0x7F00/4,w,20);I[0x17B0/4]=0xEB0019D2;}} '''+a); open(p,'w').write(s)
p=S+"/hb/host.cpp"; s=open(p).read(); a="  if(!touch)nds->ReleaseScreen();"; assert s.count(a)==1
s=s.replace(a,'''  { static const double fl=getenv("FOLLOW")?atof(getenv("FOLLOW")):-1,f0=getenv("FT0")?atof(getenv("FT0")):0; static std::vector<std::array<double,3>> h; static double lastseen=-1; static bool vis=false;
    if(fl>=0){ u32 col=strtoul(getenv("FCOL"),0,16); long n=0,sx=0,sy=0; for(int yy=0;yy<192;yy++)for(int xx=0;xx<256;xx++)if((prev[(192+yy)*256+xx]&0xFFFFFF)==col){n++;sx+=xx;sy+=yy;}
      if(n>150){h.push_back({t,(double)sx/n,(double)sy/n}); if(!vis){vis=true;printf("CIRCLE on %.3f\\n",t);}} else if(vis){vis=false;printf("CIRCLE off %.3f at %.0f %.0f\\n",t,h.back()[1],h.back()[2]);}
      if(t>=f0){const std::array<double,3>*b=nullptr; for(auto&q:h)if(q[0]<=t-fl)b=&q; if(b&&t-fl-(*b)[0]<.05){nds->TouchScreen((int)(*b)[1],(int)(*b)[2]);touch=true;}} } }
'''+a).replace("#include <cstdarg>","#include <cstdarg>\n#include <array>"); open(p,'w').write(s)
