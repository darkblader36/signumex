# Estación completa según el plano de conjunto: despacho a 45°, diésel al fondo, tótem de Pemex, tienda OXXO de un piso con su tótem, oficinas de dos pisos de piedra gris, bardas, jardines y estacionamiento.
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

# ---------- tienda OXXO (un piso) y oficinas (dos pisos), según el plano de conjunto 2 ----------
a1,a2,a3=(-19.15,-9.63),(-14.63,-9.63),(-3.32,1.77); b1,b2,b3,b4=(-3.32,2.28),(4.84,2.28),(4.84,13.17),(-16.97,13.17); c1,c2=(-16.97,6.23),(-19.15,6.23)
PIE=Polygon([a1,a2,a3,b1,b2,b3,b4,c1,c2]); Z1=3.95   # entrepiso
TND=Polygon([a1,a2,a3,(-3.32,6.23),c2]); HT=6.3; UD=7.8   # tienda: contorno, alto y centro de la puerta
for n,c,r in(('oxrojo','#d3172a',.32),('oxama','#f3a712',.55),('oxgris','#80827b',.75),('oxosc','#3b3d3c',.5)): mat(n,c=c,r=r)
for n,c in(('oxluzr','#e21c2a'),('oxluza','#f0a929'),('oxluzb','#ffffff')): mat(n,c=c,r=.3,em=c,es=.25)
mat('empaques',tex=DC+'empaques.jpg',r=.45); mat('refri',tex=DC+'refri.jpg',r=.25,em='#ffffff',es=.5)
OX=json.load(open(DC+'oxxo.json'))
def oxxo(w,mx,d=.24): # caja luminosa con el logotipo; w: ancho
    c=lambda k:[[(x*w,y*w) for x,y in r] for p in OX[k] for r in p]
    e=[(x*1.012,y*1.024) for x,y in c('#f0a929')[0]]; shape([e],d,'oxosc',mx@at(0,0,-d),.012,2); z=0
    for k,m in(('#f0a929','oxluza'),('#ffffff','oxluzb'),('#e21c2a','oxluzr')): shape(c(k),.012,m,mx@at(0,0,z),0); z+=.012
def marco(p,q): # x a lo largo del muro, y hacia arriba, z hacia afuera
    d=(Vector((*q,0))-Vector((*p,0))); L=d.length; d/=L; return Matrix(((d.x,0,d.y,p[0]),(d.y,0,-d.x,p[1]),(0,1,0,0),(0,0,0,1))),L
def muro(p,q,z0,z1,m,hue=(),t=.25,off=0):
    F,L=marco(p,q); g=rbx(.004,z0,L-.004,z1)
    for u,z,w,h in hue: g=g.difference(rbx(u,z,u+w,z+h))
    solid(g,t,m,F@at(0,0,off-t),0); return F,L
def ventana(F,u,z,w,h,n=1,m='cristal',off=0,hz=(),fr=.05,rec=.14,mm='grafito'): # marco, montantes y cristal remetido
    K=F@at(u+w/2,z+h/2,off); shape([rr(w,h,.004,1),rr(w-2*fr,h-2*fr,.004,1)[::-1]],rec+.02,mm,K@at(0,0,-rec-.02))
    for i in range(1,n): shape([[(-w/2+i*w/n-fr/2,-h/2),(-w/2+i*w/n+fr/2,-h/2),(-w/2+i*w/n+fr/2,h/2),(-w/2+i*w/n-fr/2,h/2)]],.07,mm,K@at(0,0,-rec+.005))
    for y in hz: shape([[(-w/2,y-fr/2),(w/2,y-fr/2),(w/2,y+fr/2),(-w/2,y+fr/2)]],.06,mm,K@at(0,0,-rec+.005))
    ms=m if isinstance(m,(list,tuple)) else [m]*n
    for i in range(n):
        if ms[i]=='luna': luna(K@at(0,0,-rec+.006),-w/2+i*w/n,-h/2,w/n,h)
        elif ms[i]: shape([[(-w/2+i*w/n,-h/2),(-w/2+(i+1)*w/n,-h/2),(-w/2+(i+1)*w/n,h/2),(-w/2+i*w/n,h/2)]],.012,ms[i],K@at(0,0,-rec))
def caja(F,u0,u1,z0,z1,d0,d1,m,b=0): # prisma en el sistema del muro; d: distancia hacia afuera
    shape([[(u0,z0),(u1,z0),(u1,z1),(u0,z1)]],d1-d0,m,F@at(0,0,d0),b)
def puerta(F,u,w=.95,h=2.15,m='grafito'): caja(F,u,u+w,.15,.15+h,-.1,-.02,m,.004); caja(F,u+w-.16,u+w-.12,1.05,1.35,-.02,.04,'acero',.004)
def mezcla(n,k): r=random.Random(k); return ['cristalb' if r.random()<.45 else 'cristal' for _ in range(n)]
def tienda_oxxo():
    # --- fachada diagonal: 16.06 m, puerta al centro, amarillo a la izquierda y gris a la derecha ---
    F,L=marco(a2,a3); zs,zv=.5,2.75; al=dict(mm='alu',fr=.055)
    g=rbx(0,0,L,3.95).difference(unary_union([rbx(.95,zs,UD-1.6,zv),rbx(UD-1.15,.15,UD+1.15,zv),rbx(UD+1.6,zs,L-.9,zv)])); ga=unary_union([rbx(0,zs,UD-1.6,3.95),rbx(0,2.98,L,3.95)])
    solid(g.intersection(ga),.3,'oxama',F@at(0,0,-.3),0); solid(g.difference(ga),.3,'oxgris',F@at(0,0,-.3),0)
    ventana(F,.95,zs,UD-2.55,zv-zs,4,None,0,(),**al); ventana(F,UD+1.6,zs,L-.9-UD-1.6,zv-zs,4,None,0,(),**al); ventana(F,UD-1.15,.15,2.3,zv-.15,2,None,0,(),.06,mm='acero')
    # costado hacia la avenida, con su propio letrero, y costado hacia la salida
    F2,L2=marco(a1,a2); g=rbx(-.012,0,L2,3.95).difference(rbx(.9,.95,3.6,zv)); solid(g.intersection(rbx(-1,.5,9,9)),.3,'oxama',F2@at(0,0,-.3),0); solid(g.difference(rbx(-1,.5,9,9)),.3,'oxgris',F2@at(0,0,-.3),0); ventana(F2,.9,.95,2.7,zv-.95,2,'cristal',0,(),**al)
    F3,L3=muro(c2,a1,0,3.95,'oxgris',[(13.6,.15,.95,2.15)],.3); puerta(F3,13.6)
    # franja roja con remate gris
    R=lambda d:TND.buffer(d,join_style=2).difference(TND.buffer(-.3,join_style=2)).intersection(rbx(-30,-30,-3.325,6.23))
    solid(R(.34),.42,'oxgris',at(0,0,3.86),0); solid(R(.50),1.86,'oxrojo',at(0,0,4.28),0); solid(R(.54),.10,'oxgris',at(0,0,6.14),0)
    for f,l,n in((F,L,8),(F2,L2,2),(F3,L3,8)):
        for i in range(n+1): caja(f,l*i/n-.006,l*i/n+.006,4.29,6.13,.495,.503,'oxosc')
    # caja del letrero sobre la puerta y luces de la entrada
    caja(F,UD-2.75,UD+2.75,3.6,7.0,-.3,1.05,'oxgris',.02); oxxo(4.7,F@at(UD,5.32,1.25),.2)
    for u in(-1.6,0,1.6): quad(.2,.2,tuple(F@Vector((UD+u,3.597,.55))),(-1,0,0),(0,1,0),'luzplaza')
    for u in(1.4,3.2,5.0-.2,11.2,12.9,14.6): quad(.18,.18,tuple(F@Vector((u,3.857,.17))),(-1,0,0),(0,1,0),'luzplaza')
    caja(F2,.55,L2-.55,4.05,6.55,.3,.75,'oxgris',.02); oxxo(3.0,F2@at(L2/2,5.3,.93),.18)
    # orilla amarilla de la banqueta, topes y botes
    caja(F,.4,L-.3,.0,.155,1.17,1.262,'oxama',.004)
    global M
    for i in range(7):
        u=-4.6+(i+.5)*2.5
        if 6.4<u<9.6 or u<.3: continue
        M=F@at(u,0,2.05)@Matrix.Rotation(-pi/2,4,'X'); tube([(-.8,0,-.02),(-.8,0,.09),(-.72,0,.12),(.72,0,.12),(.8,0,.09),(.8,0,-.02)],.05,'oxama',poly=True,res=3); M=Matrix()
    for s in(-1,1): x,y,_=F@Vector((UD+s*1.75,0,.45)); cyl(.2,.95,x,y,.15,'oxgris',.02); cyl(.13,.02,x,y,1.09,'oxosc')
    # azotea
    flat(TND.buffer(-.25),5.55,'grava2')
    for x,y in((-15.5,-3.6),(-13.6,-1.6),(-15.8,2.8)): equipo(x,y,5.55)
def equipo(x,y,z):
    box(1.7,1.1,1.0,x,y,z+.62,'lamina',.03); shape([rr(.8,.8,.39,8)],.04,'grafito',at(x-.35,y,z+1.12)); shape([rr(.5,.5,.24,8)],.04,'grafito',at(x+.5,y,z+1.12)); box(1.5,.9,.14,x,y,z+.07,'grafito',0)
def interior(): # acomodo del plano: cuarto frío de 10 puertas, dos góndolas, caja, exhibidores junto al cristal y bodega
    global M
    flat(TND.buffer(-.28),.16,'pisotienda'); PL=Polygon([(-16.8,-9.4),(-14.6,-9.4),(-3.6,1.6),(-3.6,3.68),(-15.86,3.68),(-16.8,2.67)]); H=3.05
    flat(unary_union([rbx(-20,-10+i*.6,0,-9.994+i*.6) for i in range(25)]+[rbx(-19+i*.6,-10,-18.994+i*.6,5) for i in range(28)]).intersection(PL),.1612,'junta')
    flat(PL.buffer(.1),H+.01,'blanco'); 
    for o in [o for o in GR['plaza'][-1:]]: o.data.flip_normals()
    for x,y in((-15.2,2.4),(-11.65,2.4),(-8,2.4),(-15.2,.2),(-11.65,.2),(-8,.2),(-15.2,-2),(-11.65,-2),(-15.2,-4.4),(-12.9,-4.2),(-15.2,-6.9),(-5.2,2.4)): quad(1.2,.3,(x,y,H),(-1,0,0),(0,1,0),'luztienda')
    # muros interiores
    def pared(p,q,z0=.15,z1=H,m='muro'): f,l=marco(p,q); caja(f,0,l,z0,z1,-.12,0,m); return f,l
    pared((-16.8,-9.4),(-16.8,.2)); f1,_=pared((-16.8,.2),(-16.8,2.67)); f2,_=pared((-16.8,2.67),(-15.86,3.68)); f3,_=pared((-15.86,3.68),(-3.6,3.68)); pared((-3.6,3.68),(-3.6,1.7)); pared((-14.6,-9.35),(-16.8,-9.35)) if 0 else None
    # refrigeradores
    def refri(f,u,n,w=.61):
        caja(f,u-.05,u+n*w+.05,.15,.28,0,.05,'oxosc'); caja(f,u-.05,u+n*w+.05,2.26,2.72,0,.10,'oxrojo'); caja(f,u-.05,u+n*w+.05,2.24,2.27,0,.11,'oxama')
        for i in range(n):
            a=u+i*w; k=(i+n)%4; c=f@Vector((a+w/2,1.26,.035)); quad(w-.08,1.86,tuple(c),tuple(f.to_3x3()@Vector((1,0,0))),(0,0,1),'refri',(k/4+.004,.02,(k+1)/4-.004,1))
            shape([[(a,.28),(a+w,.28),(a+w,2.24),(a,2.24)],[(a+.04,.33),(a+.04,2.19),(a+w-.04,2.19),(a+w-.04,.33)]],.05,'alu',f,0); caja(f,a+w-.075,a+w-.05,.95,1.55,.05,.085,'acero')
    refri(f1,.02,4,.605); refri(f2,.38,1); refri(f3,.12,9-3); refri(f3,4.05,2)
    # café y bebidas, al fondo a la derecha
    caja(f3,5.7,9.0,.15,1.05,0,.65,'oxosc',.01); caja(f3,5.66,9.04,1.05,1.10,0,.69,'piedra'); caja(f3,5.7,9.0,2.2,2.72,0,.10,'oxrojo')
    for i in range(4): a=5.95+i*.74; caja(f3,a,a+.42,1.10,1.72,.08,.55,('negro','alu')[i%2],.02); caja(f3,a+.08,a+.34,1.45,1.62,.55,.56,'lcd') ; caja(f3,a+.1,a+.32,1.12,1.14,.5,.6,'acero')
    # góndolas y exhibidor central
    for cx,y0,y1 in((-13.07,-1.22,2.38),(-10.22,-1.22,2.38)):
        for s in(1,-1): M=at(cx,(y0+y1)/2,.15)@Matrix.Rotation(pi/2,4,'Z')@at(0,-s*.02,0); estante(0,0,y1-y0-.7,4,s)
        for s in(1,-1): M=at(cx,(y0+y1)/2+s*(y1-y0-.7)/2,.15)@Matrix.Rotation(pi if s>0 else 0,4,'Z'); estante(0,-.02,.86,4,1)
    M=at(-12.25,-4.24,.15)@Matrix.Rotation(pi/2,4,'Z'); box(1.4,.8,.45,0,0,.225,'oxrojo',.01)
    for s in(1,-1): M=at(-12.25,-4.24,.15)@Matrix.Rotation(pi/2,4,'Z')@at(0,-s*.02,.36); estante(0,0,1.3,2,s)
    # caja: mostrador en L, exhibidor atrás y pantalla
    M=Matrix(); box(.75,2.95,.95,-14.62,-3.66,.625,'oxrojo',.02,3); box(1.85,.7,.95,-15.85,-4.79,.625,'oxrojo',.02,3); box(.85,3.05,.05,-14.62,-3.66,1.12,'blanco',.01); box(1.9,.8,.05,-15.9,-4.79,1.12,'blanco',.01); box(.765,2.95,.09,-14.62,-3.66,.98,'oxama',.004)
    for y in(-3.0,-4.3): box(.05,.42,.3,-14.72,y,1.42,'negro',.01); box(.2,.2,.02,-14.75,y,1.155,'negro',.003); box(.04,.04,.14,-14.75,y,1.22,'negro',0); box(.14,.2,.06,-14.42,y+.42,1.17,'negro',.01)
    M=at(-16.62,-7.35,.15)@Matrix.Rotation(-pi/2,4,'Z')@Matrix.Rotation(pi,4,'Z'); estante(0,0,4.0,6,1); M=Matrix()
    f,l=marco((-16.8,-9.35),(-16.8,-5.2)); caja(f,.05,l,2.42,2.95,0,.45,'oxrojo',.01); oxxo(1.0,f@at(l/2,2.68,.47),.02)
    # congeladores junto al cristal
    F,L=marco(a2,a3)
    for u in(10.7,12.35): M=F@at(u,.15,-.85)@Matrix.Rotation(-pi/2,4,'X'); box(1.5,.75,.85,0,0,.425,'blanco',.04,3); box(1.44,.69,.03,0,0,.87,'cristal',.01); box(1.51,.76,.18,0,0,.6,'oxrojo',.01); M=Matrix()
mat('vidrio',c='#0a0f0d',r=.03)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'oficinas.py')).read())
def oficinas():
    global M
    H1,H2,H3=8.0,8.3,8.5; m1=(-.25,2.28); X0,X1=4.84+.85,5.0
    # losa y azoteas
    ALTO=Polygon([(-14.55,13.17),(-14.55,9.97),(-11.9,9.97),(-11.9,8.5),(-6.5,8.5),(-6.5,6.23),(-3.32,6.23),(-3.32,2.28),(4.84,2.28),(4.84,13.17)]); flat(ALTO.buffer(-.2),7.5,'grava2'); flat(PIE.difference(TND).buffer(-.2).difference(ALTO),4.3,'grava2')
    # cuerpo de pizarra con la ventanilla de pago
    F,L=muro(b1,m1,0,H2,'pizarra',[(1.03,1.42,.62,1.0)]); ventana(F,1.03,1.42,.62,1.0,1,'luna'); caja(F,.62,2.12,1.12,1.2,-.05,.32,'acero',.005)
    # cuerpo claro de dos pisos con la ventana enmarcada
    x=.14; F,L=marco(m1,b2); F,L=muro(m1,b2,0,H1,'piedra',[(1.67,5.47,2.11,1.07),(3.23,1.0,1.6,1.4),(.13,.15,2.24,2.62)],.4,x); ventana(F,1.67,5.47,2.11,1.07,2,'luna',x,(),.05,.2); ventana(F,3.23,1.0,1.6,1.4,2,'luna',x)
    shape([[(1.27,5.05),(4.18,5.05),(4.18,6.95),(1.27,6.95)],[(1.67,5.47),(1.67,6.54),(3.78,6.54),(3.78,5.47)]],.16,'grafito',F@at(0,0,x),.006); caja(F,0,.02,0,H1,-.05,x,'piedra'); caja(F,-.06,L+.02,H1,H1+.1,-.3,x+.08,'grafito',.005); caja(F,0,L,H1-.24,H1-.2,x-.01,x+.02,'lineaplaza')
    # portal de acceso: 3.35 m de ancho y 4.40 m de alto
    p0,p1=-.42,2.93; solid(rbx(p0,0,p1,4.4).difference(rbx(p0+.55,.0,p1-.56,2.9)),.86,'pizarra',F@at(0,0,0),0); caja(F,p0-.03,p1+.03,4.4,4.46,-.0,.9,'grafito',.005); caja(F,p0+.55,p1-.56,2.87,2.9,.8,.85,'lineaplaza')
    text('OFICINAS',.36,.04,'letraluz',F@at((p0+p1)/2,3.62,.862),F8); u0,u1=p0+.55,p1-.56
    shape([[(u0,.15),(u0+.05,.15),(u0+.05,2.72),(u1-.05,2.72),(u1-.05,.15),(u1,.15),(u1,2.79),(u0,2.79)]],.2,'grafito',F@at(0,0,-.2))
    for u in(u0+.5,u1-.5): quad(.18,.18,tuple(F@Vector((u,2.897,.5))),(-1,0,0),(0,1,0),'luzplaza')
    # costado derecho, con el volumen volado del baño
    F,L=muro(b2,b3,0,H1,'piedra',[(1.0,1.0,1.4,1.4),(3.6,2.0,.8,.6),(5.4,2.0,.8,.6),(7.6,.15,.95,2.15),(1.1,5.0,2.4,1.5),(7.6,5.0,2.4,1.5)]); ventana(F,1.0,1.0,1.4,1.4,1,'luna'); ventana(F,3.6,2.0,.8,.6,1,'luna'); ventana(F,5.4,2.0,.8,.6); puerta(F,7.6); ventana(F,1.1,5.0,2.4,1.5,2,'luna'); ventana(F,7.6,5.0,2.4,1.5,2,'luna')
    caja(F,4.64,6.64,3.87,H3,-.1,.85,'pizarra'); caja(F,4.6,6.68,H3,H3+.08,-.1,.9,'grafito'); caja(F,5.3,5.98,6.4,6.95,.84,.87,'grafito'); caja(F,5.35,5.93,6.45,6.9,.865,.875,'cristalb')
    # fondo: servicios, sala de juntas volada y cochera
    F,L=muro(b3,b4,0,3.95,'pizarra',[(1.0,.15,.95,2.15),(2.4,.15,1.9,2.15),(5.0,.15,.95,2.15),(8.6,1.0,2.2,1.4),(12.2,.15,.95,2.15)]); puerta(F,1.0); puerta(F,2.4,1.9); puerta(F,5.0); puerta(F,12.2); ventana(F,8.6,1.0,2.2,1.4,2,'luna')
    F,L=muro(b3,(-14.55,13.17),3.95,H1,'piedra',[(1.3,5.0,2.6,1.5),(12.2,5.0,5.2,1.5),(5.42,3.95,4.86,2.8)]); ventana(F,1.3,5.0,2.6,1.5,2,'luna'); ventana(F,12.2,5.0,5.2,1.5,4,['luna']*3+['cristal'])
    caja(F,5.3,10.4,3.87,3.945,-.1,.8,'pizarra'); caja(F,5.3,10.4,6.76,H3,-.1,.8,'pizarra'); caja(F,5.3,5.4,3.945,6.76,-.1,.8,'pizarra'); caja(F,10.3,10.4,3.945,6.76,-.1,.8,'pizarra'); caja(F,5.26,10.44,H3,H3+.08,-.1,.85,'grafito')
    solid(rbx(5.4,3.945,10.3,6.76).difference(rbx(6.26,4.91,9.46,6.59)),.1,'pizarra',F@at(0,0,.7),0); ventana(F,6.26,4.91,3.2,1.68,4,'luna',.85,(),.05,.1)
    # cochera de un piso, con cortina y rampa
    F,L=muro(b4,c1,0,4.4,'pizarra',[(.5,.0,5.9,2.9)]); caja(F,.5,6.4,0,2.9,-.2,-.14,'grafito')
    for i in range(18): caja(F,.52,6.38,.05+i*.16,.17+i*.16,-.14,-.12,'lamina')
    muro((-14.4,13.17),b4,3.95,4.4,'pizarra'); caja(F,0,L,4.4,4.45,-.3,.03,'grafito')
    # muros altos que se ven sobre la tienda
    def alto(p,q,z,m,hue=(),z0=4.3):
        f,l=muro(p,q,z0,z,m,hue)
        for i,(u,a,w,h) in enumerate(hue): ventana(f,u,a,w,h,max(1,round(w/1.1)),mezcla(4,i+7))
        caja(f,-.03,l+.03,z,z+.06,-.3,.03,'grafito')
    alto((-14.55,13.17),(-14.55,9.97),H1,'piedra'); alto((-14.55,9.97),(-11.9,9.97),H1,'piedra'); alto((-11.9,9.97),(-11.9,8.5),H3,'pizarra'); alto((-11.9,8.5),(-6.5,8.5),H3,'pizarra',[(1.2,6.75,3.2,.75)]); alto((-6.5,8.5),(-6.5,6.23),H1,'piedra'); alto((-6.5,6.23),(-3.32,6.23),H1,'piedra',[(.6,6.6,2.0,.75)]); alto((-3.32,6.23),(-3.32,2.28),H2,'pizarra',[(1.0,6.7,2.0,.75)])
    box(.2,.75,3.95,-3.24,2.0,1.975,'pizarra',0); box(.2,4.6,.5,-3.24,4.0,4.1,'pizarra',0)
    f,l=marco((-3.32,2.4),(-.25,2.4)); caja(f,0,l,H2,H2+.06,-.3,.15,'grafito'); f,l=marco((-.25,2.28),(-.25,6)); caja(f,0,l,H1,H2,-.02,.1,'pizarra')
    for x,y in((-9,11),(1,8),(2.6,10.6)): equipo(x,y,7.5)
def plaza():
    global G,M
    G='plaza'; tienda_oxxo(); interior(); oficinas(); interior_oficinas()
def estante(x,y,w,lv,s): # góndola con productos
    box(w,.04,lv*.36+.1,x,y,(lv*.36+.1)/2,'blanco',0)
    for i in range(lv):
        box(w,.36,.025,x,y-s*.18,.1+i*.36,'blanco',0); box(w,.012,.045,x,y-s*.366,.1+i*.36,'oxrojo' if i%2 else 'oxama',0); a=x-w/2+.04
        while a<x+w/2-.16:
            c=random.randrange(32); pw=random.uniform(.10,.17); ph=random.uniform(.18,.29); u,v=c%8/8,1-(c//8+1)/4
            for r in range(random.randint(2,4)):
                if a>x+w/2-.16: break
                box(pw-.008,.2,ph,a+pw/2,y-s*.24,.115+i*.36+ph/2,'empaques',0).data.materials
                quad(pw-.008,ph,(a+pw/2,y-s*.3405,.115+i*.36+ph/2),(s,0,0),(0,0,1),'empaques',(u+.004,v+.006,u+.121,v+.244)); a+=pw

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
    # tótem de OXXO: poste rojo y caja luminosa de dos caras, en la isla del frente
    ax,ay=px(430,1098); M=at(ax,ay,.1)@Matrix.Rotation(pi/2,4,'Z'); FR=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1))); b=M
    box(1.1,1.1,.22,0,0,.11,'concreto',.02); box(.62,.62,.04,0,0,.24,'oxosc',.004); lathe([(.2,0),(.2,7.6)],'oxrojo',at(0,0,.24),32); box(3.72,.5,1.80,0,0,8.62,'oxosc',.05,3)
    for q in(-.24,.24):
        for w in(-.24,.24): cyl(.03,.05,q,w,.25,'acero',.003,12)
    for k in(0,1): M=b@Matrix.Rotation(k*pi,4,'Z'); oxxo(3.8,FR@at(0,8.62,.30),.07)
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
    if os.environ.get('SOLO')=='oficinas': # solo el edificio de oficinas, para revisarlo rápido
        G='plaza'; flat(PIE,.15,'blanco'); flat(rbx(-40,-40,40,40),0,'asfalto2'); oficinas(); interior_oficinas(); juntar(); luz(); bpy.ops.wm.save_as_mainfile(filepath=S+'plz-ofi.blend'); sys.exit()
    despacho(); TX0,TY0=px(984,1070); TR=90; totem(); plaza(); jardin(); suelo(); arbol(); arbol(900,1.0,0,5,'arbusto','hoja2',0)
    G='vidrio'; F,L=marco(a2,a3); caja(F,.55,L-.55,.15,2.75,-.13,-.12,'vidrio')
    juntar()
    for g in('techo','totem','jardin','diesel','plaza','oficina'):
        o=OB[g]; bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35)); o.select_set(False)
    for i,x in enumerate((-4.1,4.1)):
        o=OB['isla'] if i==0 else bpy.data.objects.new('isla2',OB['isla'].data)
        if i: sc.collection.objects.link(o)
        o.matrix_world=CAN@at(x,-1.3,0)
    poner('arbol',ARBOLES); poner('arbusto',ARBUSTOS); luz(); bpy.ops.wm.save_as_mainfile(filepath=S+'plz.blend')
