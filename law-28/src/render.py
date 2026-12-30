import bpy,sys,time
b,out,pct,spp=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);F=[int(x) for x in sys.argv[5:]]
bpy.ops.wm.open_mainfile(filepath=b,use_scripts=False);exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/refine.py').read());S=bpy.context.scene;S.render.engine='CYCLES';c=S.cycles;c.device='CPU';c.samples=spp;c.use_denoising=True;c.max_bounces=4;c.volume_bounces=0;c.use_adaptive_sampling=True;c.adaptive_threshold=.05
S.render.resolution_percentage=pct;S.render.use_persistent_data=True;S.render.image_settings.file_format='PNG'
for f in F: a=time.time();S.frame_set(f);S.render.filepath=f'{out}/{f:04d}.png';bpy.ops.render.render(write_still=True);print('T',f,round(time.time()-a,1),flush=True)
