import sys,os;sys.path.insert(0,'games/usm120/notes')
os.environ['HOST']='out/host/b/host'
import host_scenes as h,glob
from PIL import Image
S=Image.new('RGB',(256*5,384))
for i,n in enumerate(('levels','park','suburb','chinatown','football')):
    h.host('st'+n,.3,'--state-in',h.state(n),'--shot','0.2'); f=glob.glob(h.OUT+f'/st{n}_*.ppm')[0]; S.paste(Image.open(f),(256*i,0)); os.remove(f)
S.save('out/usm/st.png')
