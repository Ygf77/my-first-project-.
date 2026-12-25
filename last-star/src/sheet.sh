#!/bin/bash
# sheet.sh SCALE COLS OUT.jpg [shots]: contact sheet from the GL renderer
cd "$(dirname "$0")/.."; D=$(mktemp -d); python3 -c "
import sys;sys.path.insert(0,'src')
from cams import *
R=dict(void=(0,6.0));R.update({n:s['t'] for n,s in S.items() if n!='arm'})
for n,t in R.items():
    if '$4' and n not in '$4'.split(','): continue
    a,b=[round(x*FPS) for x in t];st=(b-a-2)//($2-1);print(n,a+1,a+1+($2-1)*st,st)" > $D/l
xargs -P 3 -L 1 sh -c 'OMP_NUM_THREADS=1 NS=3 python3 src/gl.py $2 $3 $4 $0/$2 $1 $5 2>&1 | tail -3' $D $1 < $D/l
i=0; for n in $(cut -d' ' -f1 $D/l); do for f in $(ls $D/$n | head -$2); do ln -s $D/$n/$f $D/$(printf %03d $i).jpg; i=$((i+1)); done; done
ffmpeg -y -loglevel error -i $D/%03d.jpg -vf "tile=$2x$((i/$2)):padding=3" -frames:v 1 -q:v 3 $3; echo $i; rm -r $D
