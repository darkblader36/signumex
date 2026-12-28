import bpy
S=__import__('os').environ['TRABAJO']+'/'; bpy.ops.wm.open_mainfile(filepath=S+'lm.blend')
for m in bpy.data.materials:
    for n in list(m.node_tree.nodes) if m.node_tree else []:
        if n.type=='TEX_IMAGE' and m.name in('piso','concreto'): m.node_tree.nodes.remove(n)  # texturas repetidas: se cargan aparte
for o in list(bpy.data.objects):
    if o.type=='LIGHT': bpy.data.objects.remove(o)
    elif o.type=='MESH' and o.data.uv_layers: o.data.uv_layers.active_index=0; o.data.uv_layers[0].active_render=True
bpy.ops.export_scene.gltf(filepath=S+'est.glb',export_format='GLB',export_apply=False,export_image_format='JPEG',export_jpeg_quality=88,export_animations=False,export_cameras=False,export_lights=False)
