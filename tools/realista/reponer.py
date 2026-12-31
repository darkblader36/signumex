# reponer.py <grupo>…: tras cambiar una parte en plaza.py, la pasa de plz.blend a plz-lm.blend con sus coordenadas de luz, sin tocar las demás. Después: noche.py y hornear solo lo que cambió
import bpy,os,sys
S=os.environ['TRABAJO']+'/'; N=sys.argv[1:]; bpy.ops.wm.open_mainfile(filepath=S+'plz-lm.blend')
for n in N:
    if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
ya={m.name:m for m in bpy.data.materials}
with bpy.data.libraries.load(S+'plz.blend') as (a,b): b.objects=list(N)
for o in b.objects:
    bpy.context.scene.collection.objects.link(o); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    for i,m in enumerate(o.data.materials): o.data.materials[i]=ya.get(m.name.split('.')[0],m)
    l=o.data.uv_layers.new(name='LM'); o.data.uv_layers.active=l; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    if o.name in('plaza','oficina'): bpy.ops.mesh.quads_convert_to_tris()
    bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=dict(plaza=.0006,oficina=.0006,jardin=.001,totem=.0015).get(o.name,.002),area_weight=0,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); print('repuesto',o.name,len(o.data.polygons),[m.name for m in o.data.materials])
bpy.ops.wm.save_as_mainfile(filepath=S+'plz-lm2.blend'); os.replace(S+'plz-lm2.blend',S+'plz-lm.blend')
