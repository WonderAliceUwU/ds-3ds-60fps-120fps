"""Copy a state of the stock core or of the Retroid (.st, .st.xz, .cst) with the rf core's revision in its header, so the rf
core accepts it:  rfstate.py <in> <out>"""
import sys,lzma
h=bytes.fromhex('9fa3232b1418edb486df56f03bafdebbffccad81')
src,dst=sys.argv[1:3]; b=bytearray((lzma.open if src.endswith('.xz') else open)(src,'rb').read())
i=b.find(b'CST\x1b'); print(len(b),"header at",i,b[i+12:i+32].hex()[:8]); assert i>=0; b[i+12:i+32]=h; open(dst,'wb').write(b)
