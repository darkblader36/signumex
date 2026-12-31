# noche.py: pasa <escena>-lm.blend a noche y guarda <escena>-noche.blend. Enciende lo que el manual Nivel 2 pide iluminar (pág. 11, 18, 23 a 26, 102 a 113, 128 y 147) y las luces del camión.
import bpy,os,math
from mathutils import Vector
S=os.environ['TRABAJO']+'/'; E=os.environ.get('ESCENA','est'); bpy.ops.wm.open_mainfile(filepath=S+('lm.blend' if E=='est' else E+'-lm.blend')); sc=bpy.context.scene
bpy.data.objects['sol'].hide_render=True
for n in sc.world.node_tree.nodes:
    if n.type=='TEX_ENVIRONMENT': n.image=bpy.data.images.load(S+'noche.hdr')
    if n.type=='MAPPING': n.inputs['Rotation'].default_value[2]=0
    if n.type=='BACKGROUND': n.inputs[1].default_value=.6
# (grupo, material): intensidad. El color sale del propio material o de su textura
LUZ={('techo','lampara'):42,('techo','led'):5,('techo','verde'):.95,('techo','acrilico'):2.2,('techo','rojoluz'):1.5,
 ('totem','led'):6,('totem','acrilico'):2.4,('totem','rojoluz'):1.6,('totem','tabletas'):1.7,
 ('isla','led'):5,('isla','letras'):.9,('isla','verde'):.45,('isla','lcd'):1.3,('isla','panel'):1.0,('isla','agua'):.35,
 ('tienda','luztienda'):22,('tienda','led'):5,('tienda','letras'):2.4,
 ('plaza','oxluzr'):2.0,('plaza','oxluza'):2.0,('plaza','oxluzb'):2.4,('plaza','refri'):1.6,('plaza','lcd'):1.2,('jardin','oxluzr'):1.8,('jardin','oxluza'):1.8,('jardin','oxluzb'):2.2,
 ('plaza','luztienda'):22,('plaza','luzplaza'):26,('oficina','luzof'):17,('oficina','pantof'):1.2,('plaza','lineaplaza'):6,('plaza','letraluz'):2.6,('plaza','cristalb'):.6,('jardin','lampara'):0,('jardin','lineaplaza'):6,('jardin','letraluz'):1.6,
 ('diesel','led'):5,('diesel','letras'):.9,('diesel','verde'):.45,('diesel','lcd'):1.3,('diesel','panel'):1.0,('diesel','agua'):.35,
 ('tractor','faro'):5,('tractor','ambar'):3,('tractor','calavera'):1.6,('remolque','ambar'):3,('remolque','calavera'):2.6}
if E=='plz': LUZ={k:v for k,v in LUZ.items() if k[0] not in('tractor','remolque')}  # estacionado y descargando: luces apagadas
hecho={}
for o in bpy.data.objects:
    if o.type!='MESH': continue
    g=o.name.rstrip('0123456789')
    for i,m in enumerate(o.data.materials):
        k=(g,m.name.split('.')[0]); s=LUZ.get(k)
        if m.name.startswith('n_') or not m.node_tree: continue
        b=m.node_tree.nodes['Principled BSDF']
        if k not in hecho: # copia propia: el mismo material puede estar encendido en un grupo y apagado en otro
            c=m.copy(); c.name='n_'+'_'.join(k); b=c.node_tree.nodes['Principled BSDF']; t=c.node_tree; e=b.inputs['Emission Color']
            for l in list(e.links): t.links.remove(l)
            if s:
                L=b.inputs['Base Color'].links
                if k[1] not in('led','lampara','luztienda','luzplaza','lineaplaza','luzof'):
                    if k[1]=='cristalb': e.default_value=(1,.62,.27,1)
                    elif L: t.links.new(L[0].from_socket,e)
                    else: e.default_value=b.inputs['Base Color'].default_value
                b.inputs['Emission Strength'].default_value=s
            else: b.inputs['Emission Strength'].default_value=0
            hecho[k]=c
        o.data.materials[i]=hecho[k]
def foco(n,p,t,w,ang,col,r=.12,bl=.6):
    l=bpy.data.lights.new(n,'SPOT'); l.energy=w; l.spot_size=math.radians(ang); l.spot_blend=bl; l.color=col; l.shadow_soft_size=r; o=bpy.data.objects.new(n,l); sc.collection.objects.link(o); o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
CAL=(1,.72,.42)
if E=='plz':
    for x,y in((-28.15,20),(-28.15,2),(-28.15,-17),(28.15,22),(28.15,4),(28.15,-14),(-13,30.65),(9.5,30.65)): foco('arbotante',(x,y,5.9),(x*.97,y*.97,0),900,150,(1,.80,.55))
    for x in(-50,-22,44,72): foco('farol',(x,-46,8.5),(x,-44.6,0),2600,150,CAL)
elif E!='est':
    for x in(-33.5,-16,19,46): foco('farol',(x,-35.4,8.5),(x,-34.2,0),2600,150,CAL)
    foco('farol',(1.5,-37.5,8.5),(1.5,-33.6,0),2600,150,CAL); foco('farol',(37.8,-6,8.5),(36.6,-6,0),2600,150,CAL); foco('farol',(37.8,22,8.5),(36.6,22,0),2600,150,CAL)
if E=='log':
    for y in(-1,1): foco('faro',(8.52,-32.35+y*.97,1.15),(24,-32.35+y*1.3,.45),13000,44,(1,.93,.82),.06,1)
    s=bpy.data.objects['sombra'].data # suelo de noche: tramo más largo, para que entren los faros
    for v in s.vertices: v.co.x=-20 if v.co.x<0 else 27; v.co.z=.004
sc.cycles.use_light_tree=True; sc.cycles.sample_clamp_indirect=4; bpy.ops.wm.save_as_mainfile(filepath=S+E+'-noche.blend')
