# star position at every cut -> comp/cuts.jsx
import sys,os,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cams import *
o=['void','salt','hands','face','forest','giants','whale','stair','release','arm','eye','sky'];S2=dict(S,void=dict(t=(0,6.0)));out=[]
def pt(n,c):
    if n=='void': return [960,540]
    x,y,z=project(*cam(n,c),starpos(n,c));return [round(float(np.clip(x,300,1620)),1),round(float(np.clip(y,120,960)),1)]
for i,n in enumerate(o):
    t=S2[n]['t'];q=dict(n=n,a=t[0],b=t[1])
    if i: c=(t[0]+S2[o[i-1]]['t'][1])/2;q['ci']=round(c,3);q['pi']=pt(n,c)
    if i<len(o)-1: c=(S2[o[i+1]]['t'][0]+t[1])/2;q['co']=round(c,3);q['po']=pt(n,c)
    out.append(q)
open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../comp/cuts.jsx'),'w').write('// written by src/cuts.py\nvar CUTS = '+json.dumps(out)+';\n')
