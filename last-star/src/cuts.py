# the edit and the star position at every cut -> comp/cuts.jsx
import sys,os,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cams import *
o=list(EDIT);out=[]
def pt(n,c):
    if n=='void': return [960,540]
    c=world(n,c);x,y,z=project(*cam(n,c),starpos(n,c));return [round(float(np.clip(x,300,1620)),1),round(float(np.clip(y,120,960)),1)]
for i,n in enumerate(o):
    a,b=[f/FPS for f in EDIT[n]];q=dict(n=n,a=round(a,4),b=round(b,4))
    if i: c=(a+EDIT[o[i-1]][1]/FPS)/2;q['ci']=round(c,3);q['pi']=pt(n,c)
    if i<len(o)-1: c=(EDIT[o[i+1]][0]/FPS+b)/2;q['co']=round(c,3);q['po']=pt(n,c)
    out.append(q)
open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../comp/cuts.jsx'),'w').write('// written by src/cuts.py\nvar CUTS = '+json.dumps(out)+';\n')
