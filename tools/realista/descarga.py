# Pone el camión de Logistics (log-lm.blend) en el área de descarga de la estación completa (plz-lm.blend). Correr después de «hornear.py uv» y antes de noche.py
import bpy,os
from mathutils import Matrix
S=os.environ['TRABAJO']+'/'; N=('tractor','remolque','rotulo'); bpy.ops.wm.open_mainfile(filepath=S+'plz-lm.blend')
for n in N:
    if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
with bpy.data.libraries.load(S+'log-lm.blend') as (a,b): b.objects=[n for n in N if n in a.objects]
X=Matrix.Translation((20.95,-14.7,0))@Matrix.Rotation(1.5707963267948966,4,'Z')@Matrix.Translation((2.5,32.35,0))  # mismo lugar que «camion» en js/visor3d.js
for o in b.objects: bpy.context.scene.collection.objects.link(o); o.matrix_world=X@o.matrix_world; o.hide_render=False; print('camion',o.name,[round(v,1) for v in o.matrix_world@o.data.vertices[0].co],len(o.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=S+'plz-lm2.blend'); os.replace(S+'plz-lm2.blend',S+'plz-lm.blend')
