import bpy
O=bpy.data.objects
O['ENV_cliff'].location=(0,-2.35,-3.35)
for i,(x,y,top,s) in enumerate(((-2.5,-3.4,-1.0,1.7),(2.6,-3.0,-1.5,1.8),(0,-2.6,-4.2,2.0),(-1.8,-1.9,-6.,1.7),(2.2,-2.2,-7.,1.9),(.3,-3.,-9.,2.4))): O[f'ENV_cliffrock_{i:02d}'].location=(x,y,top-3.64*s*1.15)
for i,(x,y) in {0:(-21,24),1:(20,28),4:(-20,52),5:(21,56)}.items(): O[f'ENV_far_{i:02d}'].location.x=x; O[f'ENV_far_{i:02d}'].location.y=y
for n in bpy.data.materials['MAT_stone'].node_tree.nodes:
    if n.type=='TEX_NOISE': n.inputs['Distortion'].default_value=.25; n.inputs['Scale'].default_value=3.2
    if n.type=='BUMP': n.inputs['Strength'].default_value=.8
O['LGT_lantern'].data.energy=90; bpy.data.materials['MAT_goldseam'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=9
import math,random
from mathutils import Vector
R=random.Random(5)
for i in range(4):   # the first four come at the very last moment, straight up under the foot
    o=O[f'BRG_stone_{i:02d}'];o.animation_data_clear();y=.62+1.25*i;L=2.02+(y-.62)/1.3;tgt=Vector((R.uniform(-.05,.05),y,-.23));st=Vector((R.uniform(1.2,2.6)*(-1)**i,y+1.6,-6.5));r0=Vector([R.uniform(-2.2,2.2) for _ in range(3)]);d=.62
    for k in range(11):
        u=k/10;e=1-(1-u)**2;f=(L-d+d*u)*24+1;o.location=st.lerp(tgt,e);o.rotation_euler=r0*(1-e)**1.2;o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f)
    for k,dz in ((1.5,-.06),(4,.015),(7,0)): o.location=tgt+Vector((0,0,dz));o.keyframe_insert('location',frame=L*24+1+k)
O['LGT_fill'].data.energy=2.6;O['LGT_fill'].data.color=(.26,.46,1.)
for n in bpy.data.materials['MAT_FOG_haze'].node_tree.nodes:
    if n.type=='PRINCIPLED_VOLUME': n.inputs['Color'].default_value=(.62,.76,1.,1)
for n in bpy.data.materials['MAT_FOG_sea'].node_tree.nodes:
    if n.type=='PRINCIPLED_VOLUME': n.inputs['Color'].default_value=(.66,.80,1.,1)
