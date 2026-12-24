import sys; from pg import *; from routes import *; from PIL import Image
n=sys.argv[1]; T=[float(x) for x in sys.argv[2].split(",")]; st,k,secs=R[n]
host(os.environ.get("V","original"),max(T)+.1,"--state-in",st,"--shot",",".join(map(str,T)),"--out",S+"sh"+n,k=k,binary=S+"tr/b/host")
W=Image.new("RGB",(192*8,288*-(-len(T)//8)))
for i,t in enumerate(T): W.paste(Image.open(S+f"sh{n}_{t:05.1f}.ppm").resize((192,288)),(192*(i%8),288*(i//8)))
W.save(S+f"sheet_{n}.png")
