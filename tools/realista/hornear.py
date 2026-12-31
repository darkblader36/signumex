# hornear.py uv | <grupo> tamaño muestras | pano
import bpy,sys,time,numpy as np
S=__import__('os').environ['TRABAJO']+'/'; a=sys.argv[1:]; E=__import__('os').environ.get('ESCENA','est'); L_=S+('lm.blend' if E=='est' else E+'-lm.blend'); P_='' if E=='est' else E+'-'; NO=bool(__import__('os').environ.get('NOCHE'))
if NO: L_=S+E+'-noche.blend'; P_='n-'+P_  # de noche: primero noche.py
if E=='log': # camión: se hornea dentro del exterior ya armado
    GL=('tractor','remolque','rotulo')
    if a[0]=='uv':
        bpy.ops.wm.open_mainfile(filepath=S+'log.blend')
        for g in GL:
            o=bpy.data.objects[g]; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; l=o.data.uv_layers.new(name='LM'); o.data.uv_layers.active=l
            bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.004,area_weight=0,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
        bpy.ops.wm.save_as_mainfile(filepath=S+'log-uv.blend'); bpy.ops.wm.open_mainfile(filepath=S+'ext-lm.blend')
        with bpy.data.libraries.load(S+'log-uv.blend') as (x,y): y.objects=list(GL)
        for o in y.objects: bpy.context.scene.collection.objects.link(o)
        me=bpy.data.meshes.new('sombra'); me.from_pydata([(-14,-35.55,.009),(12,-35.55,.009),(12,-23.45,.009),(-14,-23.45,.009)],[],[(0,1,2,3)]); l=me.uv_layers.new(name='LM')
        for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))): l.data[i].uv=c
        me.materials.append(bpy.data.materials['asfalto']); bpy.context.scene.collection.objects.link(bpy.data.objects.new('sombra',me)); bpy.ops.wm.save_as_mainfile(filepath=L_); sys.exit()
if a[0]=='uv':
    bpy.ops.wm.open_mainfile(filepath=S+E+'.blend')
    if E=='plz': GS=(('isla',.0012),('techo',.0012),('totem',.0015),('plaza',.0008),('oficina',.0006),('jardin',.001),('diesel',.002),('arbol',.003),('arbusto',.004),('pintura',.003),('patio',(-30,-32.5,60,65)),('calle',(-90,-90,180,180)))
    else: GS=(('isla',.0012),('techo',.002),('tienda',.002),('piso',0)) if E=='est' else (('techo',.0012),('totem',.0015),('tienda',.0015),('jardin',.002),('pintura',.004),('patio',0),('calle',(-76,-82,160,160)))
    for g,mg in GS:
        o=bpy.data.objects[g]; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
        if g=='isla': # caras que nunca se ven
            import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); mi=o.data.materials.find('amarillo'); L=o.data.uv_layers[0].name
            D=[f for f in bm.faces if (f.normal.z<-.9 and f.calc_center_median().z<.24 and f.calc_area()>.01) or (f.material_index==mi and abs(f.normal.z)>.9 and f.calc_area()>1)]; print('ocultas',len(D),sum(f.calc_area() for f in D)); bmesh.ops.delete(bm,geom=D,context='FACES'); bm.to_mesh(o.data); bm.free()
        if isinstance(mg,tuple): # plano grande: posición en metros
            l=o.data.uv_layers.new(name='LM')
            for p in o.data.polygons:
                for i in p.loop_indices: c=o.data.vertices[o.data.loops[i].vertex_index].co; l.data[i].uv=((c.x-mg[0])/mg[2],(c.y-mg[1])/mg[3])
            continue
        l=o.data.uv_layers.new(name='LM'); o.data.uv_layers.active=l
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        if E!='est' and g in('techo','plaza','oficina'): bpy.ops.mesh.quads_convert_to_tris()  # esquinas curvas: mismas caras al calcular y al exportar
        if mg==0: bpy.ops.uv.reset()
        else: bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=mg,area_weight=0,scale_to_bounds=False)
        bpy.ops.object.mode_set(mode='OBJECT'); l=o.data.uv_layers['LM']; u=np.empty(len(l.data)*2,dtype='f4'); l.data.foreach_get('uv',u); print(g,u.min(),u.max())
    bpy.ops.wm.save_as_mainfile(filepath=L_); sys.exit()
bpy.ops.wm.open_mainfile(filepath=L_); sc=bpy.context.scene; bpy.data.objects['vidrio'].hide_render=True; 'lunas' in bpy.data.objects and setattr(bpy.data.objects['lunas'],'hide_render',True); t0=time.time(); sc.cycles.use_denoising=True
if E=='log':
    bpy.data.objects['sombra'].hide_render=a[0] not in('sombra','sombra0')
    for g in GL: bpy.data.objects[g].hide_render=a[0] in('sombra0','pano') or (g=='rotulo' and a[0]!='rotulo')
if a[0]=='pano':
    c=bpy.data.cameras.new('p'); c.type='PANO'; c.panorama_type='EQUIRECTANGULAR'; o=bpy.data.objects.new('p',c); sc.collection.objects.link(o); o.location=(2.9,.1,1.5) if E=='est' else (8,-8,3) if E=='plz' else (13,-15,3.2) if E=='ext' else (13,-30.5,1.9); o.rotation_euler=(np.pi/2,0,-np.pi/2); sc.camera=o
    sc.render.resolution_x,sc.render.resolution_y=1024,512; sc.cycles.samples=96; sc.render.image_settings.file_format='HDR'; sc.view_settings.view_transform='Raw' if 0 else 'Standard'; sc.render.filepath=S+P_+'pano.hdr'; bpy.ops.render.render(write_still=True); print('pano',time.time()-t0); sys.exit()
if E=='plz' and 'rotulo' in bpy.data.objects: bpy.data.objects['rotulo'].hide_render=a[0]!='rotulo'
if E=='plz' and a[0]=='patio': bpy.data.objects['pintura'].hide_render=True  # la pintura no debe dejar sombra en el piso
g,n,sp=a[0],int(a[1]),int(a[2]); o=bpy.data.objects[g.rstrip('0')]; im=bpy.data.images.new('b',n,n,float_buffer=True,alpha=False); im.colorspace_settings.name='Non-Color'
for m in o.data.materials: m.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=0; x=m.node_tree.nodes.new('ShaderNodeTexImage'); x.image=im; m.node_tree.nodes.active=x
for x in bpy.data.objects: x.select_set(False)
o.select_set(True); bpy.context.view_layer.objects.active=o; o.data.uv_layers.active=o.data.uv_layers['LM']; sc.cycles.samples=sp
if g=='oficina': sc.cycles.use_light_tree=True; sc.cycles.sample_clamp_indirect=2  # cuartos con muchas luces chicas
b=sc.render.bake; b.use_pass_direct=b.use_pass_indirect=True; b.use_pass_color=False; b.margin=8 if n>1500 else 4
bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=b.margin)
p=np.empty(n*n*4,dtype='f4'); im.pixels.foreach_get(p); p=p.reshape(n,n,4)[::-1,:,:3]; np.save(f'{S}lm_{P_}{g}.npy',p); print(g,'t',round(time.time()-t0),'min/med/max',p.min(),np.median(p),p.max(),'ocupado',(p.sum(2)>0).mean())
