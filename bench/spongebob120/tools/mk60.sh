#!/bin/zsh
# original at 60 against the 60 fps codes: 2 frames a step in both
sed -e "s/M(\*((1,2,st,'heap.txt') if os.environ.get('OO') else (2,int(os.environ.get('A9','4')),st,C)))/M(1,int(os.environ.get('A9','2')),st,C)/" -e "s/v-sh0<3 and len(pp)==4/v-sh0<1 and len(pp)==2/" -e "s/M(1,4,st,\"heap.txt\")/M(1,4,st,'heap.txt')/" mk.py > mk60.py
