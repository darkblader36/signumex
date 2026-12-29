# hornear.py uv | <grupo> tamaño muestras | pano
import bpy,sys,time,numpy as np
S=__import__('os').environ['TRABAJO']+'/'; a=sys.argv[1:]; E=__import__('os').environ.get('ESCENA','est'); L_=S+('lm.blend' if E=='est' else E+'-lm.blend'); P_='' if E=='est' else E+'-'
if a[0]=='uv':
    bpy.ops.wm.open_mainfile(filepath=S+E+'.blend')
    for g,mg in(('isla',.0012),('techo',.002),('tienda',.002),('piso',0)) if E=='est' else (('techo',.0012),('totem',.0015),('tienda',.0015),('jardin',.002),('pintura',.004),('patio',0),('calle',-1)):
        o=bpy.data.objects[g]; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
        if g=='isla': # caras que nunca se ven
            import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); mi=o.data.materials.find('amarillo'); L=o.data.uv_layers[0].name
            D=[f for f in bm.faces if (f.normal.z<-.9 and f.calc_center_median().z<.24 and f.calc_area()>.01) or (f.material_index==mi and abs(f.normal.z)>.9 and f.calc_area()>1)]; print('ocultas',len(D),sum(f.calc_area() for f in D)); bmesh.ops.delete(bm,geom=D,context='FACES'); bm.to_mesh(o.data); bm.free()
        if mg<0: # plano grande: posición en metros
            l=o.data.uv_layers.new(name='LM')
            for p in o.data.polygons:
                for i in p.loop_indices: c=o.data.vertices[o.data.loops[i].vertex_index].co; l.data[i].uv=((c.x+76)/160,(c.y+82)/160)
            continue
        l=o.data.uv_layers.new(name='LM'); o.data.uv_layers.active=l
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        if E!='est' and g=='techo': bpy.ops.mesh.quads_convert_to_tris()  # esquinas curvas: mismas caras al calcular y al exportar
        if mg==0: bpy.ops.uv.reset()
        else: bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=mg,area_weight=0,scale_to_bounds=False)
        bpy.ops.object.mode_set(mode='OBJECT'); l=o.data.uv_layers['LM']; u=np.empty(len(l.data)*2,dtype='f4'); l.data.foreach_get('uv',u); print(g,u.min(),u.max())
    bpy.ops.wm.save_as_mainfile(filepath=L_); sys.exit()
bpy.ops.wm.open_mainfile(filepath=L_); sc=bpy.context.scene; bpy.data.objects['vidrio'].hide_render=True; t0=time.time(); sc.cycles.use_denoising=True
if a[0]=='pano':
    c=bpy.data.cameras.new('p'); c.type='PANO'; c.panorama_type='EQUIRECTANGULAR'; o=bpy.data.objects.new('p',c); sc.collection.objects.link(o); o.location=(2.9,.1,1.5) if E=='est' else (13,-15,3.2); o.rotation_euler=(np.pi/2,0,-np.pi/2); sc.camera=o
    sc.render.resolution_x,sc.render.resolution_y=1024,512; sc.cycles.samples=96; sc.render.image_settings.file_format='HDR'; sc.view_settings.view_transform='Raw' if 0 else 'Standard'; sc.render.filepath=S+P_+'pano.hdr'; bpy.ops.render.render(write_still=True); print('pano',time.time()-t0); sys.exit()
g,n,sp=a[0],int(a[1]),int(a[2]); o=bpy.data.objects[g]; im=bpy.data.images.new('b',n,n,float_buffer=True,alpha=False); im.colorspace_settings.name='Non-Color'
for m in o.data.materials: m.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=0; x=m.node_tree.nodes.new('ShaderNodeTexImage'); x.image=im; m.node_tree.nodes.active=x
for x in bpy.data.objects: x.select_set(False)
o.select_set(True); bpy.context.view_layer.objects.active=o; o.data.uv_layers.active=o.data.uv_layers['LM']; sc.cycles.samples=sp
b=sc.render.bake; b.use_pass_direct=b.use_pass_indirect=True; b.use_pass_color=False; b.margin=8 if n>1500 else 4
bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=b.margin)
p=np.empty(n*n*4,dtype='f4'); im.pixels.foreach_get(p); p=p.reshape(n,n,4)[::-1,:,:3]; np.save(f'{S}lm_{P_}{g}.npy',p); print(g,'t',round(time.time()-t0),'min/med/max',p.min(),np.median(p),p.max(),'ocupado',(p.sum(2)>0).mean())
