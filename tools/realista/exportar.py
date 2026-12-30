import bpy,os
E=os.environ.get('ESCENA','est')
S=__import__('os').environ['TRABAJO']+'/'; bpy.ops.wm.open_mainfile(filepath=S+('lm.blend' if E=='est' else E+'-lm.blend'))
for m in bpy.data.materials:
    for n in list(m.node_tree.nodes) if m.node_tree else []:
        if n.type=='TEX_IMAGE' and m.name.split('.')[0] in('piso','concreto','piedra','pizarra'): m.node_tree.nodes.remove(n)  # texturas repetidas: se cargan aparte
for o in list(bpy.data.objects):
    if o.type=='LIGHT': bpy.data.objects.remove(o)
    elif o.type=='MESH' and o.data.uv_layers: o.data.uv_layers.active_index=0; o.data.uv_layers[0].active_render=True
if E=='plz': # el camión se carga aparte (camion.glb)
    for o in list(bpy.data.objects):
        if o.name in('tractor','remolque','rotulo'): bpy.data.objects.remove(o)
if E=='log':
    for o in list(bpy.data.objects):
        if o.name not in('tractor','remolque','rotulo'): bpy.data.objects.remove(o)
bpy.ops.export_scene.gltf(filepath=S+E+'.glb',export_format='GLB',export_apply=False,export_image_format='JPEG',export_jpeg_quality=88,export_animations=False,export_cameras=False,export_lights=False)
