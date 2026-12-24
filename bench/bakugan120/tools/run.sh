#!/bin/zsh
# usage: run.sh NAME SECS "KEYS" "SHOTS" [extra host args...]
S=<repo>/out/bakugan120/t; H=$S/build-host/host
cd <repo>
N=$1; T=$2; K=$3; SH=$4; shift 4
mkdir -p $S/o; rm -f $S/o/${N}_*.ppm
REFRESH=${REFRESH:-1} ARM9X=${ARM9X:-1} $H "roms/Bakugan - Battle Brawlers.nds" --secs $T --save "local/saves/Bakugan - Battle Brawlers.sav" --keys "$K" --shot "$SH" --out $S/o/$N "$@" 2>/dev/null | grep -v '^W '
.venv/bin/python - $S/o $N <<'P'
import sys,glob
from PIL import Image
d,n=sys.argv[1:]
fs=sorted(glob.glob(f'{d}/{n}_*.ppm'))
if fs:
  im=Image.new('RGB',(256*len(fs),384))
  for i,f in enumerate(fs): im.paste(Image.open(f),(256*i,0))
  im.save(f'{d}/{n}.png')
P
