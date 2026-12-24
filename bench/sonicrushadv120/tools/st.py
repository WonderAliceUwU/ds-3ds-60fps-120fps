import sys,os; sys.path.insert(0,os.getcwd()); os.environ.setdefault("WM",os.getcwd()+"/hw/b/libwm.dylib")
import wm; from wm import *
wm.ROM=os.getcwd()+"/sra/sra.nds"
def SM(state=None,refresh=1,arm9=4,codes=None):
    m=M(refresh,arm9,sav=None,codes=codes)
    if state: m.load(os.getcwd()+"/sra/st/%s.mln"%state)
    return m
def ssave(m,n): os.makedirs("sra/st",exist_ok=True); m.save(os.getcwd()+"/sra/st/%s.mln"%n)
