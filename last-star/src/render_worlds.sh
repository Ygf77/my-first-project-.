#!/bin/bash
# render_worlds.sh OUT [shots]: every world at full size, resumable, in small pieces
cd "$(dirname "$0")/.."; mkdir -p "$1"; export LP_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 -c "
import sys;sys.path.insert(0,'src')
from cams import *
for n,(a,b) in EDIT.items():
    if n=='arm' or ('$2' and n not in '$2'.split(',')): continue
    for f in range(a,b+1,45): print(n,f,min(b,f+44),'$1/'+n)" | xargs -P ${P:-3} -L 1 python3 src/gl.py
