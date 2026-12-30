# Estación completa según el plano de conjunto: despacho a 45°, diésel al fondo, tótem, plaza comercial de piedra gris (propuesta), bardas, jardines y estacionamiento.
# El centro del predio (60 × 65 m) es el origen. La avenida queda en −Y. El plano no se incluye en el repositorio.
import os,sys
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'exterior.py')).read())
from shapely.ops import unary_union
from mathutils.geometry import tessellate_polygon
R2=2**.5
def tmat(n,f,s,**k): # textura repetida en metros (solo para vistas previas; el visor la carga aparte)
    m=mat(n,tex=f,**k); t=m.node_tree
    for x in list(t.nodes):
        if x.type=='TEX_IMAGE': u=x.inputs[0].links[0].from_socket; mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/s,1/s,1); t.links.new(u,mp.inputs[0]); t.links.new(mp.outputs[0],x.inputs[0])
tmat('piedra',S+'pz/tx/piedra-clara.jpg',4.0,r=.7); tmat('pizarra',S+'pz/tx/piedra-oscura.jpg',3.0,r=.5)
mat('grafito',c='#2b2d30',r=.45,m=.4); mat('cristal',c='#1d2a31',r=.04); mat('cristalb',c='#1d2a31',r=.04); mat('luzplaza',c='#ffffff',em='#ffe9c8',es=9); mat('lineaplaza',c='#ffffff',em='#ffe3b8',es=1.5); mat('letraluz',c='#f4f5f5',r=.35,em='#fff4e2',es=.2)
mat('asfalto2',c='#4d4d4f',r=.85); mat('amarillop',c='#e2a713',r=.6); mat('azulp',c='#1f4fa8',r=.6); mat('hoja',c='#4d6b2c',r=.6); mat('hoja2',c='#3f5f2b',r=.6); mat('tronco',c='#5e4b3a',r=.9); mat('barda',c='#c9cac8',r=.85)
STONE=('piedra','pizarra'); add0=add
def add(me,m,uv=None,smooth=True): # la piedra lleva sus coordenadas a lo largo de cada muro
    o=add0(me,m,uv,smooth and m not in STONE)
    if m in STONE:
        me=o.data; l=me.uv_layers[0]
        for p in me.polygons:
            n=p.normal; t=Vector((-n.y,n.x,0)).normalized() if abs(n.z)<.8 else None
            for i in p.loop_indices: c=me.vertices[me.loops[i].vertex_index].co; l.data[i].uv=(c.dot(t),c.z) if t else (c.x,c.y)
    return o
def flat(g,z,m): # superficie horizontal
    for p in getattr(g,'geoms',[g]):
        if p.is_empty or p.geom_type!='Polygon': continue
        rs=[[Vector((x,y,z)) for x,y in list(r.coords)[:-1]] for r in(p.exterior,*p.interiors)]; V=[v for r in rs for v in r]; F=[]
        for t in tessellate_polygon(rs):
            a,b,c=(V[i] for i in t); F.append(t if (b-a).cross(c-a).z>0 else t[::-1])
        me=bpy.data.meshes.new('f'); me.from_pydata(V,[],F); add(me,m,smooth=False)
px=lambda x,y:((x-542)/15.79,(621-y)/15.79)   # punto del plano (hoja a 60 ppp) → metros

# ---------- despacho ----------
CAN=Matrix.Translation((1.2,-20.4,0))@Matrix.Rotation(pi/4,4,'Z'); HC=4.5
def guarda(y,x=0,w=1.0):
    tube([(x-w/2,y,0),(x-w/2,y,.55),(x-w/2,y,.78),(x-w/2,y,.9),(x-w/2+.12,y,.9),(x-.1,y,.9),(x+.1,y,.9),(x+w/2-.12,y,.9),(x+w/2,y,.9),(x+w/2,y,.78),(x+w/2,y,.55),(x+w/2,y,0)],.045,'negro',res=4,u=8)
    for s in(-w/2,w/2):
        cyl(.09,.012,x+s,y,0,'acero')
        for z in(.36,.52): cyl(.0462,.085,x+s,y,z,'amarillo',.001)
def base_isla(L,w=1.3):
    shape([rr(w,L,.3,10)],.2,'concreto',Matrix(),.012); shape([rr(w+.015,L+.015,.305,10)],.145,'amarillo',Matrix.Translation((0,0,.018)),.004)
def mueble(): # exhibidor de aceites
    global M; H=1.6
    prof=[(-.27,0),(.27,0),(.27,H-.2)]+[(.15+.12*math.cos(t*pi/16),H-.2+.12*math.sin(t*pi/16)) for t in range(1,7)]+[(-.27,H)]; Q=lambda y:Matrix(((1,0,0,0),(0,0,-1,y),(0,1,0,0),(0,0,0,1)))
    for y in(-.29,.30): shape([prof],.02,'negro',Q(y),.003)
    shape([[(x+.001,z+.002) for x,z in prof[2:]]+[(x*1.045+.001,z+.016) for x,z in reversed(prof[2:])]],.62,'verde',Q(.31),.002); box(.02,.56,1.3,0,0,.65,'negro',.002); box(.53,.57,.08,0,0,.04,'negro',.004); box(.52,.57,.42,0,0,H-.31,'negro',.004); m=M
    for k in(0,1): M=m@Matrix.Rotation(k*pi,4,'Z'); pemex(.36,FX(.2655,-.18,H-.38),.004)
    M=m
    for i in range(3):
        z=.08+i*.34
        if i: box(.53,.57,.012,0,0,z,'negro',.002)
        for s in(1,-1):
            for j in range(5): bottle(s*.155,-.216+j*.108,z+.008,s)
def isla_plano(L=3.5,W=1.2,c=.88): # isla del plano: angosta al centro
    n,m=.96,1.2; P=Polygon([(-W/2,-L/2),(W/2,-L/2),(W/2,-m),(c/2,-n),(c/2,n),(W/2,m),(W/2,L/2),(-W/2,L/2),(-W/2,m),(-c/2,n),(-c/2,-n),(-W/2,-m)]).buffer(-.12).buffer(.24).buffer(-.12)
    C=lambda g:[list(g.exterior.coords)[:-1][::1 if g.exterior.is_ccw else -1]]
    shape(C(P),.2,'concreto',Matrix(),.012); shape(C(P.buffer(.0075)),.145,'amarillo',Matrix.Translation((0,0,.018)),.004); guarda(L/2+.3); guarda(-L/2-.3)
def satelite(): # segundo surtidor del tráiler: silueta inclinada y filo verde como el mobiliario del manual
    global M; W,H=.70,1.92; w=W/2; r=.13; b=M.copy(); h=H-.16
    top=[(w-r+r*math.cos(t*pi/20),h-r+r*math.sin(t*pi/20)) for t in range(0,9)]+[(-w,H)]
    box(.34,W-.04,.05,0,0,.025,'hueco',.004); shape([[(-w,.05),(w,.05)]+top],.36,'negro',FX(-.18),.012,3)
    e=[(w,.05)]+top; o=[(w+.022,.05)]+[(w-r+(r+.022)*math.cos(t*pi/20),h-r+(r+.022)*math.sin(t*pi/20)) for t in range(0,9)]+[(-w,H+.022)]
    shape([e+o[::-1]],.385,'verde',FX(-.1925),.003); box(.385,.05,H-.03,0,-w-.012,(H-.03)/2+.05,'alu',.018,4)
    for k in(0,1):
        M=b@Matrix.Rotation(k*pi,4,'Z'); pemex(.46,FX(.181,-.25,1.60),.006)
        shape([rr(.60,.86,.03,cy=1.10)],.022,'plastico',FX(.172),.006,3)
        shape([rr(.55,.46,.02,cy=.37)],.014,'gris',FX(.174),.003); face(.52,.4085,.1885,0,.37,'tapa')
        text('Diesel',.09,.002,'letras',FX(.1945,-.085,1.30),F8); box(.006,.24,.008,.195,-.085,1.235,'verde',0)
        y=.18; shape([rr(.2,.44,.035,cy=1.21),rr(.156,.39,.025,cy=1.21)[::-1]],.03,'gris',FX(.186,y),.006,3); face(.17,.40,.1952,y,1.21,'hueco'); box(.05,.12,.03,.21,y,1.03,'plastico',.006)
        m=M; M=m@Matrix.Translation((-.10,0,0)); nozzle(y,1.24,'negro')
        tube([(.386,y,.985),(.392,y,.86),(.43,y-.004,.62),(.44,y-.03,.38),(.43,y-.12,.24),(.42,y-.23,.24),(.41,y-.36,.38),(.39,y-.45,.70),(.36,y-.47,1.10),(.335,y-.47,1.42),(.30,y-.47,1.50)],.0125,'hule',res=4,u=10)
        M=m; box(.03,.07,.09,.19,y-.47,1.50,'acero',.01,3)
    M=b
def bote(): # contenedor de basura del manual: negro mate, interior verde y boca en V
    Q=Matrix(((1,0,0,0),(0,0,-1,.165),(0,1,0,0),(0,0,0,1))); a=.175
    shape([[(-a,.03),(a,.03),(a,.97),(0,.79),(-a,.97)]],.33,'negro',Q,.004); box(.31,.29,.03,0,0,.015,'hueco',0)
    shape([[(a,.97),(0,.79),(-a,.97),(-a,.985),(0,.806),(a,.985)][::-1]],.31,'verde',Q@Matrix.Translation((0,0,.01)),0)
    for x in(-a,a):
        for y in(-.165,.165): box(.022,.022,.955,x*.985,y*.985,.507,'verde',.004)
def poste(): # extintor y paro de emergencia
    global M; m=M; cyl(.09,.015,0,0,0,'acero'); cyl(.045,1.62,0,0,.01,'alu',.006); box(.09,.16,.18,.05,0,1.42,'amarillo',.012,3)
    M=m@Matrix.Translation((.095,0,1.42))@Matrix.Rotation(pi/2,4,'Y'); lathe([(.028,0),(.028,.02),(.042,.024),(.042,.036),(.03,.046)],'rojo',n=28)
    M=m@Matrix.Translation((.135,0,.55)); lathe([(0,0),(.07,0),(.08,.012),(.08,.40),(.074,.44),(.05,.475),(.028,.49),(.028,.51)],'rojo',n=32); patch(.0808,-1.0,1.0,.12,.36,0,0,'extintor'); cyl(.02,.035,0,0,.505,'acero'); box(.03,.028,.035,0,0,.555,'acero',.005)
    tube([(0,.01,.565),(0,-.06,.585),(0,-.13,.575)],.008,'negro'); tube([(0,.03,.55),(0,.10,.56),(.0,.135,.45),(.0,.12,.2),(0,.10,.1)],.0095,'hule'); box(.06,.05,.03,-.09,0,.4,'acero',.004); M=m
def modulo(nums,top): # una isla del plano: dispensario al centro, columnas, extintor, mueble de aceites y agua y aire
    global M
    base_isla(5.3); b=Matrix.Translation((0,0,.2)); M=b; dispenser(nums)
    for y in(1.45,-1.45):
        M=b@Matrix.Translation((0,y,0)); lathe([(.2,0),(.2,2.55)],'alu',n=48); lathe([(.2,2.565),(.2,top-.2)],'alu',n=48); lathe([(.196,2.54),(.196,2.58)],'hueco',n=48); lathe([(.225,0),(.225,.035),(.203,.045)],'acero',n=48)
        for k in(0,1): patch(.2015,k*pi-.62,k*pi+.62,1.40,2.40,0,0,'senales')
    M=b@Matrix.Translation((.0,-1.45,0))@Matrix.Rotation(-pi/2,4,'Z')@Matrix.Translation((.29,0,.62)); lathe([(0,0),(.07,0),(.08,.012),(.08,.40),(.074,.44),(.05,.475),(.028,.49),(.028,.51)],'rojo',n=32); patch(.0808,-1.0,1.0,.12,.36,0,0,'extintor')
    M=b@Matrix.Translation((0,-2.15,0)); mueble()
    M=b@Matrix.Translation((0,2.2,0)); box(.26,.30,1.12,0,0,.56,'negro',.012,3); box(.32,.34,.10,.02,0,1.15,'negro',.02,3,Matrix.Rotation(-.25,4,'Y')); face(.27,.4745,.1312,0,.78,'agua'); box(.012,.3,.006,.13,0,.5,'led',0)
    M=Matrix(); guarda(2.95); guarda(-2.95)
def despacho():
    global G,M
    faldon(15.42,7.35,HC,CAN,(-5.6,-1.9,1.9,5.6),(-1.9,1.9)); G='isla'; modulo((('1','87','91'),('2','87','91')),HC)
    G='diesel'; global DIE; D=Matrix.Translation((.2,24.6,0))@Matrix.Rotation(pi/2,4,'Z'); DIE=True; k=len(GR.get('diesel',[]))
    T=Matrix.Translation; isla_plano(); M=T((0,0,.2)); dispenser((('5','',''),('6','','')))
    M=T((0,1.4,.2)); box(.26,.30,1.12,0,0,.56,'negro',.012,3); box(.32,.34,.10,0,0,1.15,'negro',.02,3); face(.27,.4745,.1312,0,.78,'agua'); M=M@Matrix.Rotation(pi,4,'Z'); face(.27,.4745,.1312,0,.78,'agua')
    M=T((0,-1.4,.2)); poste(); M=T((0,-2.62,0)); mueble(); M=T((0,2.5,0)); bote(); M=Matrix()
    for x in(6.0,-6.0): # satélites para el segundo tanque del tráiler
        n=len(GR['diesel']); isla_plano(); M=T((0,0,.2)); satelite(); M=Matrix()
        for o in GR['diesel'][n:]: o.data.transform(T((x,0,0)))
    for o in GR['diesel'][k:]: o.data.transform(D)
    DIE=False

# ---------- plaza comercial ----------
a1,a2,a3=(-19.15,-9.63),(-14.63,-9.63),(-3.32,1.77); b1,b2,b3,b4=(-3.32,2.28),(4.84,2.28),(4.84,13.17),(-16.97,13.17); c1,c2=(-16.97,6.23),(-19.15,6.23)
PIE=Polygon([a1,a2,a3,b1,b2,b3,b4,c1,c2]); Z1,Z2=3.75,7.55   # entrepiso y azotea
def marco(p,q): # x a lo largo del muro, y hacia arriba, z hacia afuera
    d=(Vector((*q,0))-Vector((*p,0))); L=d.length; d/=L; return Matrix(((d.x,0,d.y,p[0]),(d.y,0,-d.x,p[1]),(0,1,0,0),(0,0,0,1))),L
def muro(p,q,z0,z1,m,hue=(),t=.25,off=0):
    F,L=marco(p,q); g=rbx(.004,z0,L-.004,z1)
    for u,z,w,h in hue: g=g.difference(rbx(u,z,u+w,z+h))
    solid(g,t,m,F@at(0,0,off-t),0); return F,L
def ventana(F,u,z,w,h,n=1,m='cristal',off=0,hz=(),fr=.05,rec=.14): # marco, montantes y cristal remetido
    K=F@at(u+w/2,z+h/2,off); shape([rr(w,h,.004,1),rr(w-2*fr,h-2*fr,.004,1)[::-1]],rec+.02,'grafito',K@at(0,0,-rec-.02))
    for i in range(1,n): shape([[(-w/2+i*w/n-fr/2,-h/2),(-w/2+i*w/n+fr/2,-h/2),(-w/2+i*w/n+fr/2,h/2),(-w/2+i*w/n-fr/2,h/2)]],.07,'grafito',K@at(0,0,-rec+.005))
    for y in hz: shape([[(-w/2,y-fr/2),(w/2,y-fr/2),(w/2,y+fr/2),(-w/2,y+fr/2)]],.06,'grafito',K@at(0,0,-rec+.005))
    ms=m if isinstance(m,(list,tuple)) else [m]*n
    for i in range(n):
        if ms[i]: shape([[(-w/2+i*w/n,-h/2),(-w/2+(i+1)*w/n,-h/2),(-w/2+(i+1)*w/n,h/2),(-w/2+i*w/n,h/2)]],.012,ms[i],K@at(0,0,-rec))
def caja(F,u0,u1,z0,z1,d0,d1,m,b=0): # prisma en el sistema del muro; d: distancia hacia afuera
    shape([[(u0,z0),(u1,z0),(u1,z1),(u0,z1)]],d1-d0,m,F@at(0,0,d0),b)
def puerta(F,u,w=.95,h=2.15,m='grafito'): caja(F,u,u+w,.15,.15+h,-.1,-.02,m,.004); caja(F,u+w-.16,u+w-.12,1.05,1.35,-.02,.04,'acero',.004)
def mezcla(n,k): r=random.Random(k); return ['cristalb' if r.random()<.45 else 'cristal' for _ in range(n)]
def plaza():
    global G,M
    G='plaza'
    # losas, azotea y banqueta perimetral
    solid(PIE.buffer(-.05),.3,'grafito',at(0,0,Z1-.32)); 
    for g,z in((PIE.buffer(-.2),Z2),): flat(g,z,'grava2')
    # --- fachada diagonal, frente al despacho (16.06 m) ---
    F,L=marco(a2,a3); hc=3.2
    caja(F,0,.55,.0,Z1,-.4,.06,'pizarra'); caja(F,L-.55,L,.0,Z1,-.4,.06,'pizarra'); caja(F,.55,L-.55,hc,Z1,-.3,.0,'pizarra')
    W=L-1.1; ud=7.8; nl=[(.55,ud-1.15,4),(ud+1.15,L-.55,4)]
    for u0,u1,n in nl: ventana(F,u0,.15,u1-u0,hc-.15,n,None,0,(.95,),.06)
    ventana(F,ud-1.15,.15,2.3,hc-.15,2,None,.0,(.75,),.07); caja(F,.55,L-.55,.0,.15,-.3,.02,'grafito')
    for s in(-.13,.13): caja(F,ud+s-.015,ud+s+.015,.95,1.75,.0,.05,'acero',.004)
    # marquesina metálica con luz
    caja(F,-.25,L+.1,3.32,3.56,0,1.55,'grafito',.012); caja(F,-.2,L+.05,3.305,3.325,1.44,1.5,'lineaplaza')
    for i in range(8): quad(.22,.22,tuple(F@Vector((1.0+i*(L-2)/7,3.317,.8))),(-1,0,0),(0,1,0),'luzplaza')
    # planta alta: marco de cantera que sobresale, cristal remetido y aletas de piedra
    x=.55; z0,z1=4.35,6.75
    muro(a2,a3,Z1,8.55,'piedra',[(.7,z0,L-1.4,z1-z0)],.6,x); n=10; w=(L-1.4)/n
    ventana(F,.7,z0,L-1.4,z1-z0,n,mezcla(n,3),.12,(),.05)
    for i in range(1,n): caja(F,.7+i*w-.11,.7+i*w+.11,z0,z1,-.02,x-.06,'piedra')
    for u in(-.0,L-.02): caja(F,u,u+.02,Z1,8.55,-.05,x,'piedra')
    # letrero sobre pizarra
    caja(F,L/2-5.3,L/2+5.3,6.98,8.32,x-.02,x+.07,'pizarra'); caja(F,L/2-5.3,L/2+5.3,6.95,6.98,x,x+.09,'lineaplaza')
    text('PLAZA COMERCIAL',.98,.07,'letraluz',F@at(L/2,7.63,x+.085),F8)
    # --- interior de la tienda, visible por el cristal ---
    IN=unary_union([Polygon([a1,a2,a3,(-3.32,6.23),c2])]).buffer(-.3); flat(IN,.16,'pisotienda'); 
    P0=Vector((*a2,0)); d=Vector((1,1.0079,0)).normalized(); nn=Vector((-d.y,d.x,0)); IM=Matrix(((d.x,nn.x,0,P0.x),(d.y,nn.y,0,P0.y),(0,0,1,.15),(0,0,0,1)))  # x: a lo largo del cristal, y: hacia adentro
    M=IM
    for y,u0,u1 in((3.0,2.2,6.4),(3.0,9.4,13.6),(5.2,2.6,6.6),(5.2,9.2,13.4)): estante((u0+u1)/2,y,u1-u0-.2,4,1); estante((u0+u1)/2,y+.05,u1-u0-.2,4,-1)
    estante(8,7.7,10.6,6,1); box(12.0,.12,3.3,8,7.8,1.65,'muro',0); box(.12,6.6,3.3,.9,3.45,1.65,'muro',0); box(.12,7.5,3.3,15.0,3.9,1.65,'muro',0)
    box(2.6,.7,1.05,3.0,1.35,.52,'grafito',.02); box(2.7,.8,.05,3.0,1.35,1.07,'piedra',0)
    quad(14.0,7.7,(8,3.95,3.24),(-1,0,0),(0,1,0),'blanco')
    for u in(2.5,5.2,8,10.8,13.5):
        for y in(1.6,4.1,6.5): quad(1.2,.3,(u,y,3.23),(-1,0,0),(0,1,0),'luztienda')
    M=Matrix()
    # --- costados de la tienda ---
    F,L=muro(a1,a2,0,8.1,'piedra',[(1.6,.9,1.3,6.0)]); ventana(F,1.6,.9,1.3,6.0,1,'cristalb',0,(-1.0,.4,1.6))
    F,L=muro(c2,a1,0,Z1,'pizarra',[(1.2,2.35,3.2,.7),(6.2,2.35,3.2,.7),(13.6,.15,.95,2.15)]); ventana(F,1.2,2.35,3.2,.7,3); ventana(F,6.2,2.35,3.2,.7,3); puerta(F,13.6)
    F,L=muro(c2,a1,Z1,8.1,'piedra',[(1.0,4.7,L-2,1.7)]); ventana(F,1.0,4.7,L-2,1.7,10,mezcla(10,5))
    muro(c1,c2,0,8.1,'piedra')
    # --- oficinas: frente ---
    F,L=muro(b1,b2,0,Z1,'pizarra',[(2.55,.15,3.45,3.0),(6.45,.95,1.4,2.2)]); ventana(F,6.45,.95,1.4,2.2,1,'cristalb')
    ventana(F,2.55,.15,3.45,3.0,3,['cristalb','cristal','cristalb'],-.05,(.75,)); caja(F,2.25,6.3,3.15,3.4,0,1.3,'grafito',.01)
    for u in(2.25,6.05): caja(F,u,u+.25,0,3.15,0,1.3,'piedra')
    for u in(3.2,4.27,5.35): quad(.18,.18,tuple(F@Vector((u,3.145,.7))),(-1,0,0),(0,1,0),'luzplaza')
    text('OFICINAS',.2,.03,'letraluz',F@at(4.27,3.275,1.305),F8)
    # volumen alto volado de cantera con lamas verticales
    o=.95; q1,q2,q3=(.35,2.28-o),(4.84+.5,2.28-o),(4.84+.5,13.17); hh=8.1
    F,L=muro(q1,q2,Z1-.1,hh,'piedra',[(.45,4.5,L-3.62,2.1)] if 0 else [(.45,4.5,4.1,2.1)]); ventana(F,.45,4.5,4.1,2.1,4,mezcla(4,8))
    for i in range(14): caja(F,.62+i*.29,.68+i*.29,4.5,6.6,-.1,.12,'grafito')
    F,L=muro(q2,q3,Z1-.1,hh,'piedra',[(1.0,4.5,4.4,2.1),(6.4,4.5,4.4,2.1)]); ventana(F,1.0,4.5,4.4,2.1,4,mezcla(4,9)); ventana(F,6.4,4.5,4.4,2.1,4,mezcla(4,10))
    muro((.35,2.4),q1,Z1-.1,hh,'piedra'); flat(rbx(.35,2.28-o,5.34,13.0).difference(PIE.buffer(-.02)),Z1-.1,'blanco'); 
    flat(rbx(.4,1.4,5.3,13.1),Z2+.004,'grava2')
    F,L=muro(b2,b3,0,Z1,'pizarra',[(.9,.95,1.6,2.0),(3.9,1.9,.9,.7),(5.6,1.9,.9,.7),(7.6,.15,.95,2.15)]); ventana(F,.9,.95,1.6,2.0,1,'cristalb'); ventana(F,3.9,1.9,.9,.7); ventana(F,5.6,1.9,.9,.7); puerta(F,7.6)
    # fondo y cochera
    F,L=muro(b3,b4,0,Z1,'pizarra',[(1.0,.15,.95,2.15),(2.4,.15,1.9,2.15),(5.0,.15,.95,2.15),(8.6,.95,2.2,1.4),(12.2,.15,.95,2.15)]); puerta(F,1.0); puerta(F,2.4,1.9); puerta(F,5.0); puerta(F,12.2); ventana(F,8.6,.95,2.2,1.4,2)
    F,L=muro((5.34,13.17),b4,Z1-.1,hh,'piedra',[(1.6,4.7,8,1.7),(12.2,4.7,8,1.7)]); ventana(F,1.6,4.7,8,1.7,6,mezcla(6,11)); ventana(F,12.2,4.7,8,1.7,6,mezcla(6,12))
    F,L=muro(b4,c1,0,Z1,'pizarra',[(.5,.0,5.9,2.9)]); caja(F,.5,6.4,0,2.9,-.2,-.14,'grafito')
    for i in range(18): caja(F,.52,6.38,.05+i*.16,.17+i*.16,-.14,-.12,'lamina')
    muro(b4,c1,Z1,hh,'piedra',[(1.4,4.7,4.1,1.7)]); ventana(F,1.4,4.7,4.1,1.7,3,mezcla(3,13))
    # --- torre de la escalera ---
    T=[(-3.9,1.55),(.35,1.55),(.35,7.2),(-3.9,7.2)]; zt=10.3
    F,L=muro(T[0],T[1],0,zt,'pizarra',[(1.55,.9,1.15,8.7)]); ventana(F,1.55,.9,1.15,8.7,1,'cristalb',0,(-2.9,-1.45,0,1.45,2.9))
    for i in(1,2,3): muro(T[i],T[(i+1)%4],0 if i==1 else Z1,zt,'pizarra')
    flat(Polygon(T).buffer(-.1),zt-.35,'grava2')
    # remates metálicos de pretil
    def remate(p,q,z,t=.34,o=.03): F,L=marco(p,q); caja(F,-o,L+o,z,z+.05,-t,o,'grafito')
    for p,q in zip(T,T[1:]+T[:1]): remate(p,q,zt)
    F,L=marco(a2,a3); caja(F,-.03,L+.03,8.55,8.6,-.1,.6,'grafito'); caja(F,0,L,Z2,8.55,-.06,-.04,'blanco')
    for p,q in((a1,a2),(c2,a1),(c1,c2),(b4,c1),((5.34,13.17),b4),(q2,q3),(q1,q2)): remate(p,q,8.1)
    # equipos en azotea
    for x,y in((-14,3),(-11.5,4.6),(-12,10),(-8,10),(2.5,9.5)):
        box(1.7,1.1,1.0,x,y,Z2+.62,'lamina',.03); shape([rr(.8,.8,.39,8)],.04,'grafito',at(x-.35,y,Z2+1.12)); shape([rr(.5,.5,.24,8)],.04,'grafito',at(x+.5,y,Z2+1.12))
    box(5,.45,.4,-10,7.4,Z2+.3,'lamina',.02)
def estante(x,y,w,lv,s): # góndola con productos
    box(w,.04,lv*.36+.1,x,y,(lv*.36+.1)/2,'blanco',0)
    for i in range(lv):
        box(w,.36,.025,x,y-s*.18,.1+i*.36,'blanco',0); a=x-w/2+.05
        while a<x+w/2-.16:
            c=random.randrange(16); pw=random.uniform(.10,.17); ph=random.uniform(.16,.29)
            for r in range(random.randint(2,4)):
                if a>x+w/2-.16: break
                o=box(pw-.01,.2,ph,a+pw/2,y-s*.22,.115+i*.36+ph/2,'paleta',0)
                for q in o.data.uv_layers[0].data: q.uv=((c+.5)/16,.5)
                a+=pw

# ---------- terreno ----------
def cama(g,m='pasto2',h=.16): # guarnición y jardín
    g=g.buffer(-.02).buffer(.02); solid(g.difference(g.buffer(-.15)),h,'banqueta',Matrix(),.012); flat(g.buffer(-.14),h-.05,m)
red=lambda g,r:g.buffer(-r).buffer(r)
P=lambda *q:Polygon([px(*p) for p in q])
CAMAS=dict(
 izq=red(P((68,108),(196,108),(190,122),(150,130),(112,142),(94,166),(88,200),(88,1060),(103,1100),(103,1134),(68,1134)),.35),
 fondo=red(P((353,108),(733,108),(733,126),(724,135),(362,135),(353,126)),.3),
 der=red(P((891,108),(1016,108),(1016,1134),(960,1134),(948,1110),(948,1085),(975,990),(975,604),(993,585),(993,240),(990,170),(960,135),(905,128),(891,120)),.35),
 tri=red(P((372,1134),(484,1134),(484,1118),(438,1060),(420,1060),(372,1118)),.45))
NARIZ=[red(Polygon([px(215+x/2.8333,385+y/2.8333) for x,y in q]),.25) for q in(((745,850),(905,662),(905,925),(872,957),(846,945)),((1356,662),(1434,662),(1420,790),(1391,900),(1372,905),(1356,885)),((1188,35),(1434,35),(1434,78),(1188,78)))]
AV=-32.5
def jardin():
    global G,M
    G='jardin'
    for k,g in CAMAS.items(): cama(g)
    for g in NARIZ: cama(g)
    # banqueta del edificio y del frente
    ban=red(PIE.buffer(1.25,join_style=2).intersection(rbx(-20.3,-12,5.85,14.2)),.05).difference(PIE.buffer(-.4)); solid(ban,.15,'banqueta',Matrix(),.015)
    for x0,x1 in((-80,-27.7),(-10.1,-3.9),(25.7,80)): solid(rbx(x0,AV-1.5,x1,AV),.15,'banqueta',Matrix(),.015)
    for x0,x1 in((-27.7,-10.1),(-3.9,25.7)): flat(rbx(x0,AV-1.5,x1,AV),.02,'banqueta')
    solid(rbx(-80,-48.4,80,-46.4),.15,'banqueta',Matrix(),.015)
    # bardas de 2.80 m con remate
    for x0,y0,x1,y1 in((-30.2,-30.5,-30,32.7),(30,-27.5,30.2,32.7),(-30,32.5,30,32.7)):
        box(x1-x0,y1-y0,2.8,(x0+x1)/2,(y0+y1)/2,1.4,'barda',0); box(x1-x0+.2,y1-y0+.2,.08,(x0+x1)/2,(y0+y1)/2,2.84,'grafito',0)
        n=int(max(x1-x0,y1-y0)/4)
        for i in range(n+1):
            t=i/n; x,y=x0+.1+(x1-x0-.2)*t,y0+.1+(y1-y0-.2)*t; box(.32,.32,2.84,x,y,1.42,'barda',0)
    # depósito de basura y tubos de venteo
    x,y=px(998,1012)
    for sx,sy,cx,cy in((2.2,.12,x,y+1),(.12,2,x+1.05,y),(2.2,.12,x,y-1)): box(sx,sy,1.8,cx,cy,.9,'piedra',0)
    for i in range(3):
        vx,vy=px(1005,806+i*18); tube([(vx,vy,0),(vx,vy,4.6)],.038,'blanco',poly=True); tube([(vx,vy,4.6),(vx,vy,4.8)],.07,'rojo',poly=True); box(.9,.06,.06,29.6,vy,2.4,'acero',0)
    # arbotantes de 6 m
    for x,y,a in ARB:
        M=at(x,y,.1)@Matrix.Rotation(a,4,'Z'); lathe([(.09,0),(.06,6)],'grafito',n=16); box(1.0,.09,.07,.5,0,6,'grafito',.01); box(.62,.26,.07,1.15,0,6,'grafito',.02); quad(.5,.2,(1.15,0,5.96),(-1,0,0),(0,1,0),'lampara'); M=Matrix()
    # anuncio de la plaza, de cantera
    ax,ay=px(984,1070); M=at(ax,ay,.1)@Matrix.Rotation(pi/2,4,'Z'); box(3.4,.55,.5,0,0,.25,'pizarra',0); box(1.0,.5,6.2,-1.05,0,3.1,'pizarra',0); box(2.1,.4,5.4,.55,0,3.2,'piedra',0); box(2.1,.42,.05,.55,0,.52,'lineaplaza',0)
    FR=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1))); b=M
    for k in(0,1):
        M=b@Matrix.Rotation(k*pi,4,'Z'); s=1-2*k
        text('PLAZA',.46,.03,'letraluz',FR@at(s*.55,5.25,.2),F8); text('COMERCIAL',.27,.03,'letraluz',FR@at(s*.55,4.85,.2),F8)
        for i in range(4): shape([rr(1.8,.72,.03)],.03,'panelp',FR@at(s*.55,4.15-i*.84,.2),.004)
    M=Matrix()
ARB=[(-29.3,20,0),(-29.3,2,0),(-29.3,-17,0),(29.3,22,pi),(29.3,4,pi),(29.3,-14,pi),(-13,31.8,-pi/2),(9.5,31.8,-pi/2)]
def suelo():
    global G,M
    G='patio'; lote=rbx(-30,AV,30,32.5); conc=unary_union([Polygon([(-19.5,AV),(30,AV),(30,-1.5),(11.5,-1.5),(11.5,14.2),(-3,14.2),(-3,2),(-21,-10.5),(-21,-19)]),rbx(-6.5,15.8,6.9,32.5),rbx(20.5,15,30,27.5)]).intersection(lote)
    import json; json.dump([list(p.exterior.coords) for p in getattr(conc,'geoms',[conc])],open(S+'plz-conc.json','w'))
    flat(conc,0,'patio'); flat(lote.difference(conc),0,'asfalto2')
    G='calle'; X=600 # llega al horizonte; fuera de ±90 m repite la luz de la orilla
    flat(rbx(-X,-46.4,X,AV-1.5),0,'asfalto'); flat(rbx(-X,-X,X,-48.4),0,'pasto'); flat(rbx(-X,AV,X,X).difference(lote),0,'pasto')
    # pintura
    G='pintura'; q=lambda x0,y0,x1,y1,w,m='pinta':flat(LineString([(x0,y0),(x1,y1)]).buffer(w/2,cap_style=2),.006,m)
    for i in range(30): q(-70+i*4.8,-40.2,-67.6+i*4.8,-40.2,.14)
    q(-90,AV-1.8,90,AV-1.8,.12); q(-90,-46.1,90,-46.1,.12)
    c=lambda x,y:px(215+x/2.8333,385+y/2.8333)
    for x in(906,1018,1131,1243,1355): q(*c(x,662),*c(x,907),.1,'pintaam')
    for y in(191,303,415,600): q(*c(1188,y),*c(1435,y),.1,'pintaam')
    d=Vector((1,1.0079)).normalized(); n=Vector((d.y,-d.x)); O=Vector(a2)+n*1.35
    for i in range(8): p=O+d*(-4.6+i*2.5); e=p+n*5; q(*p,*e,.1,'pintaam')
    # cajón accesible
    ce=O+d*(-4.6+6*2.5-1.25)+n*2.6; F=Matrix(((d.x,-n.x,0,ce.x),(d.y,-n.y,0,ce.y),(0,0,1,0),(0,0,0,1))); from shapely.geometry import Point
    g=unary_union([Point(-.12,.62).buffer(.1),LineString([(-.12,.45),(-.08,0),(.28,0),(.42,-.42),(.55,-.38)]).buffer(.055),Point(.02,-.2).buffer(.42).difference(Point(.02,-.2).buffer(.31)).difference(rbx(0,-.1,.6,.4))])
    M=F; flat(rbx(-.95,-.95,.95,.95),.0065,'azulp'); flat(g,.0075,'pinta'); M=Matrix()
    # descarga de pipas y tanques
    for x0,y0,x1,y1 in((851,219,897,367),(850,785,895,920)):
        g=P((x0,y0),(x1,y0),(x1,y1),(x0,y1)); marca=g.difference(g.buffer(-.12)); X0,Y0,X1,Y1=g.bounds
        flat(unary_union([LineString([(X0-9,Y0+i*1.1-9),(X0+9,Y0+i*1.1+9)]).buffer(.07) for i in range(-9,18)]).intersection(g).union(marca),.006,'pintaam')
    for x,ys in((934,(258,276,293,308,330)),(944,(804,818,834,850,874)),(944,(912,924,938,951,968))):
        for y in ys: X,Y=px(x,y); flat(Point(X,Y).buffer(.33),.008,'negro'); flat(Point(X,Y).buffer(.27),.010,'metal')
    def flecha(x,y,a,s=1.5):
        F=Matrix.Translation((x,y,0))@Matrix.Rotation(a-pi/2,4,'Z'); global M; M=F; flat(Polygon([(u*s,v*s) for u,v in((-.13,-1),(.13,-1),(.13,.35),(.45,.35),(0,1.15),(-.45,.35),(-.13,.35))]),.006,'pintaam'); M=Matrix()
    for x,y in((655,1005),(700,960),(610,1062),(755,1000)): flecha(*px(x,y),3*pi/4)
    flecha(*px(167,1040),-pi/2); flecha(*px(291,1060),-pi/2); flecha(*px(873,1045),pi/2); flecha(*px(130,600),-pi/2); flecha(*px(830,560),pi/2)
    for y in(185,267): flecha(*px(665,y),pi)
# ---------- vegetación ----------
def arbol(n=3000,R=2.3,H=5.2,seed=1,g='arbol',m='hoja',tr=.11):
    global G
    G=g; r=random.Random(seed); nod=[]
    if tr: tube([(0,0,0),(.05,.03,H*.3),(-.04,.06,H*.5)],tr,'tronco',[1.25,.9,.7],res=2,u=4)
    for i in range(15):
        a=i*2.4; e=r.uniform(.15,1.25); d=R*r.uniform(.45,.8); c=Vector((d*math.cos(a)*math.cos(e),d*math.sin(a)*math.cos(e),(H*.62 if tr else R*.3)+d*math.sin(e)*.95)); nod.append(c)
        if tr: tube([(-.04,.06,H*.48),tuple(c*.55+Vector((0,0,H*.24))),tuple(c)],tr*.4,'tronco',[1,.6,.25],res=1,u=4)
    V=[];F=[]
    for i in range(n):
        c=nod[i%len(nod)]; v=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,.8))).normalized()*R*.42*r.random()**.4; p=c+v; no=(v.normalized()+Vector((r.uniform(-.7,.7),r.uniform(-.7,.7),r.uniform(0,1)))).normalized(); t=no.orthogonal().normalized(); t=Matrix.Rotation(r.uniform(0,6.3),3,no)@t; b=no.cross(t); s=R*r.uniform(.055,.09); k=len(V)
        V+=[p-t*s,p+b*s*.45+no*s*.15,p+t*s,p-b*s*.45+no*s*.15]; F.append((k,k+3,k+2,k+1) if 0 else (k,k+1,k+2,k+3))
    me=bpy.data.meshes.new('h'); me.from_pydata(V,[],F); me.materials.append(MAT[m]); add(me,m,smooth=False)
# copias: [x, y, escala, giro]
ARBOLES=[(*px(110,133),1.1),(*px(90,150),.8),(-29.3,12,.95),(-29.3,-8,1.0),(-29.3,-24,.9),(*px(372,121),.75),(*px(610,121),.75),(*px(717,121),.75),(*px(975,130),1.1),(29.2,-1,1),(29.2,-6,.95),(29.2,-19,1),(29.2,14,.85)]
ARBUSTOS=[(*px(88,175),.9),(-29.3,6,.8),(-29.3,-3,.8),(-29.3,-13,.75),(-29.3,24.5,.8),(*px(80,1105),.9),(*px(390,1118),.9),(*px(445,1075),.5),(*px(470,1124),.6),(29.2,-3.5,.8),(29.2,-16.5,.8),(29.2,8.5,.8),(29.2,17.5,.8),(*px(440,121),.5),(*px(520,121),.5),(*px(660,121),.5),(*px(884/2.8333+215,900/2.8333+385),.45),(*px(1400/2.8333+215,740/2.8333+385),.5),(*px(1385/2.8333+215,850/2.8333+385),.4),(*px(1005,1110),.8),(*px(970,1118),.7)]
def poner(n,L):
    r=random.Random(2)
    for i,(x,y,s) in enumerate(L):
        o=OB[n] if i==0 else bpy.data.objects.new(f'{n}{i+1}',OB[n].data)
        if i: sc.collection.objects.link(o)
        o.matrix_world=at(x,y,.1)@Matrix.Rotation(r.uniform(0,6.28),4,'Z')@Matrix.Scale(s,4)
if os.path.basename(sys.argv[0])=='plaza.py':
    mat('grava2',c='#a9aaa8',r=.9); mat('pasto2',c='#5d7033',r=.95); mat('panelp',c='#e9eaea',r=.4)
    MAT['tabletas'].node_tree  # número de estación en blanco: ver tabletas-plaza.jpg
    for n in MAT['tabletas'].node_tree.nodes:
        if n.type=='TEX_IMAGE': n.image=img(DC+'tabletas-plaza.jpg')
    despacho(); TX0,TY0=px(430,1098); TR=90; totem(); plaza(); jardin(); suelo(); arbol(); arbol(900,1.0,0,5,'arbusto','hoja2',0)
    G='vidrio'; mat('vidrio',c='#0a0f0d',r=.03); F,L=marco(a2,a3); caja(F,.55,L-.55,.15,3.2,-.13,-.12,'vidrio')
    juntar()
    for g in('techo','totem','jardin','diesel','plaza'):
        o=OB[g]; bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35)); o.select_set(False)
    for i,x in enumerate((-4.1,4.1)):
        o=OB['isla'] if i==0 else bpy.data.objects.new('isla2',OB['isla'].data)
        if i: sc.collection.objects.link(o)
        o.matrix_world=CAN@at(x,-1.3,0)
    poner('arbol',ARBOLES); poner('arbusto',ARBUSTOS); luz(); bpy.ops.wm.save_as_mainfile(filepath=S+'plz.blend')
