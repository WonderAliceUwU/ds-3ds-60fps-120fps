import sys; from wm import *
m=M(1,2,sys.argv[1]); m.f(0,n=10)
L=[]
m2=m
exec_on(0x20c2ab8,0x20ca9f0,0x20caa2c)
m.f("LEFT",n=6)
for e in m.events():
    print(hex(e['pc']),'lr',hex(e['lr']),'line',e['line'],'sp',hex(e['sp']),hex(e['r0']),hex(e['r1']),m.st(int(e['sp']),40)[:8] if e['pc']==0x20caa2c else '')
