# vista rápida de control: ver.py salida ancho alto muestras  px py pz  tx ty tz  fov (coordenadas web)
import bpy,sys,math,os
from mathutils import Vector
S=__import__('os').environ['TRABAJO']+'/'; bpy.ops.wm.open_mainfile(filepath=S+os.environ.get('ESCENA','est')+('-noche' if os.environ.get('NOCHE') else '')+'.blend'); a=sys.argv[1:]; sc=bpy.context.scene
f=lambda v:Vector((v[0],-v[2],v[1])); p,t=f([float(x) for x in a[4:7]]),f([float(x) for x in a[7:10]])
c=bpy.data.cameras.new('c'); c.angle=math.radians(float(a[10])); o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); o.location=p; o.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler(); sc.camera=o
g=bpy.data.objects.get('vidrio'); g.hide_render=True
sc.render.resolution_x,sc.render.resolution_y=int(a[1]),int(a[2]); sc.cycles.samples=int(a[3]); sc.cycles.use_denoising=True; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=float(os.environ.get('EXPO','0')); sc.render.filepath=a[0]; bpy.ops.render.render(write_still=True)
