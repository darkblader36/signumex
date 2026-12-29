# Tractocamión con camarote y autotanque de Signumex Logistics, a escala según fotos del cliente. Se estaciona en la avenida (usa ext-lm.blend al hornear).
# Ejes locales: x hacia el frente (0 = eje delantero), y hacia la izquierda, z arriba.
import os,sys,numpy as np
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'modelo.py')).read())
import shapely
from shapely.geometry import Polygon,LineString,box as rbx
from skimage.measure import marching_cubes
from scipy.ndimage import map_coordinates
from mathutils.bvhtree import BVHTree
WX,WY=7.1,-32.35; M=at0=Matrix.Translation((WX,WY,0)); at=lambda x,y,z=0:Matrix.Translation((x,y,z))
for a in [('pintura',"#f3f4f4",.2),('cromo','#dfe3e6',.1,1),('aluminio','#c3c8cc',.3,1),('cristal','#0a0d10',.04),('chasis','#1d1f22',.5),('llanta','#17181a',.75),('goma','#131415',.6),('rin','#eceded',.3),('mangroja','#c4161a',.4),('mangazul','#1b4fb0',.4),('cintaroja','#c9181e',.3),('cintablanca','#f2f2f0',.3),('ambar','#f08a12',.25),('calavera','#b3121a',.2),('junta','#8d9296',.5)]: mat(*a)
mat('malla',tex=DC+'malla.png',r=.3,m=.6); mat('placa',tex=DC+'placa.png',r=.3,m=.85); mat('faro',tex=DC+'faro.png',r=.08); mat('rotulo',tex=DC+'rotulos.png',r=.3)
t_=MAT['rotulo'].node_tree; t_.links.new([n for n in t_.nodes if n.type=='TEX_IMAGE'][0].outputs[1],t_.nodes['Principled BSDF'].inputs['Alpha'])
KEEP=set() # mallas con normales propias

_add=add
def add(me,m,uv=None,smooth=True):
    o=_add(me,m,uv,smooth)
    if m=='placa':
        for l in o.data.uv_layers[0].data: l.uv*=6
    return o

# ---------- carrocería: volúmenes suaves (campo de distancia) ----------
class P2:
    def __init__(s,pts,r=0,cut=None,pad=.5,h=.01):
        g=Polygon(pts).buffer(0)
        if cut is not None: g=g.difference(cut)
        if r: g=g.buffer(-r).buffer(2*r).buffer(-r)
        x0,y0,x1,y1=g.bounds; s.o=(x0-pad,y0-pad); s.h=h; n,m=int((x1-x0+2*pad)/h)+1,int((y1-y0+2*pad)/h)+1
        X,Y=np.meshgrid(s.o[0]+np.arange(n)*h,s.o[1]+np.arange(m)*h,indexing='ij'); p=shapely.points(X,Y); shapely.prepare(g); d=shapely.distance(g.boundary,p); s.t=np.where(shapely.contains(g,p),-d,d).astype('f4')
    def __call__(s,x,y): x,y=np.broadcast_arrays(x,y); return map_coordinates(s.t,[(x-s.o[0])/s.h,(y-s.o[1])/s.h],order=1,mode='nearest')
def smin(a,b,k): h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*k/4
smax=lambda a,b,k:-smin(-a,-b,k)
def body(f,lo,hi,m,h=.02,err=.0012,tris=16000):
    ax=[np.arange(a,b+h,h) for a,b in zip(lo,hi)]; X,Y,Z=np.meshgrid(*ax,indexing='ij',sparse=True); F=f(X,Y,Z); F=np.broadcast_to(F,[len(a) for a in ax]).astype('f4')
    v,t,_,_=marching_cubes(F,0); gr=np.stack(np.gradient(F,h)); nr=lambda q:(lambda g:(g/np.maximum(np.linalg.norm(g,axis=0),1e-9)).T)(np.stack([map_coordinates(gr[i],q.T,order=1,mode='nearest') for i in range(3)]))
    V=v*h+np.array(lo); me=bpy.data.meshes.new('b'); me.from_pydata(V.tolist(),[],t[:,::-1].tolist()); bv=BVHTree.FromPolygons([Vector(p) for p in V],t.tolist())
    o=bpy.data.objects.new('b',me); sc.collection.objects.link(o); d=o.modifiers.new('d','DECIMATE'); d.ratio=min(1,tris/len(t)); dg=bpy.context.evaluated_depsgraph_get(); m2=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
    P=np.empty(len(m2.vertices)*3,'f4'); m2.vertices.foreach_get('co',P); N=nr((P.reshape(-1,3)-np.array(lo))/h)
    if np.mean([p.normal.dot(Vector(N[p.vertices[0]])) for p in m2.polygons])<0: m2.flip_normals()
    o=add(m2,m); o.data.normals_split_custom_set_from_vertices(N.tolist()); KEEP.add(o.name); o['k']=1; return (bv,lambda p:Vector(nr(((np.array(p)-np.array(lo))/h)[None])[0]))
def pegar(bvs,g,d,m,off=.006,h=.06,uv=None,rim=0,flipx=False):
    # proyecta un dibujo plano sobre la carrocería. d: 'der' (y−), 'izq' (y+), 'fre' (x+); el dibujo va en (x,z) o en (y,z). uv: región de la textura sobre el rectángulo del dibujo
    ray={'der':(lambda a,b:(Vector((a,-4,b)),Vector((0,1,0)))),'izq':(lambda a,b:(Vector((a,4,b)),Vector((0,-1,0)))),'fre':(lambda a,b:(Vector((5,a,b)),Vector((-1,0,0))))}[d]
    x0,y0,x1,y1=g.bounds; bm=bmesh.new(); L=bm.loops.layers.uv.new('UV'); D={}
    def vert(a,b):
        k=(round(a,4),round(b,4))
        if k in D: return D[k]
        o,r=ray(a,b); best=None
        for bv,nf in bvs:
            q=bv.ray_cast(o,r)
            if q[0] and (best is None or q[3]<best[1]): best=(q[0],q[3],nf)
        if not best: D[k]=None; return None
        n=best[2](best[0]); v=bm.verts.new(best[0]+n*off); D[k]=v; NN[v]=n; return v
    NN={}; nx,ny=max(1,round((x1-x0)/h)),max(1,round((y1-y0)/h)); ex,ey=(x1-x0)/nx,(y1-y0)/ny; shapely.prepare(g)
    for i in range(nx):
        for j in range(ny):
            q=g.intersection(rbx(x0+i*ex,y0+j*ey,x0+(i+1)*ex,y0+(j+1)*ey))
            for p in getattr(q,'geoms',[q]):
                if p.geom_type!='Polygon' or p.area<1e-7: continue
                parts=[p] if not p.interiors else [t for t in shapely.constrained_delaunay_triangles(p).geoms]
                for p in parts:
                    c=list(p.exterior.coords)[:-1]; vs=[vert(*a) for a in c]
                    vs2=[];cs=[]
                    for v,a in zip(vs,c):
                        if v and v not in vs2: vs2.append(v); cs.append(a)
                    if len(vs2)<3: continue
                    try: f=bm.faces.new(vs2)
                    except ValueError: continue
                    f.normal_update()
                    if f.normal.dot(NN[vs2[0]])<0: f.normal_flip()
                    um={v:a for v,a in zip(vs2,cs)}
                    for l in f.loops:
                        a,b=um[l.vert]; s=(a-x0)/(x1-x0); s=1-s if d=='izq' else s; t=(b-y0)/(y1-y0); l[L].uv=(uv[0]+s*(uv[2]-uv[0]),uv[1]+t*(uv[3]-uv[1])) if uv else (a/.12,b/.12)
    cn=[NN[v] for v in bm.verts]
    if rim: # canto hacia la carrocería, para piezas con relieve
        ed=[e for e in bm.edges if e.is_boundary]; new={}
        for e in ed:
            for v in e.verts:
                if v not in new: new[v]=bm.verts.new(v.co-NN[v]*rim)
        for e in ed: f=bm.faces.new((e.verts[0],e.verts[1],new[e.verts[1]],new[e.verts[0]]))
        bm.normal_update()
    me=bpy.data.meshes.new('p')
    if rim: bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    bm.to_mesh(me); bm.free(); o=add(me,m)
    if not rim: o.data.normals_split_custom_set_from_vertices(cn); o['k']=1
    return o
# medidas tomadas de la foto lateral: pixeles → metros
px=lambda *P:[((x-640)*.00589,(998-y)*.00589) for x,y in P]
R2=lambda g,r:g.buffer(-r).buffer(r)
def rp(x0,x1,z0,z1,r=.05): return rbx(x0+r,z0+r,x1-r,z1-r).buffer(r)
UV=lambda x,y,w,h:(x/2048,1-(y+h)/1536,(x+w)/2048,1-y/1536)
LOGO,PELI,CAP,ROMBO,SETIQ,PLACA=UV(0,0,2048,870),UV(4,894,892,372),UV(4,1290,892,152),UV(920,890,400,400),UV(1340,890,640,300),UV(1340,1210,420,210)

def rueda(x,y,m='cromo',doble=False,hondo=False,s=1):
    # s: lado hacia afuera (+1 izquierda). Llanta 11R22.5
    Q=at(x,y,.515)@Matrix.Rotation(-s*pi/2,4,'X'); w=.14; dentro=abs(y)<.9; n=36 if dentro else 56
    pr=[(.292,-w*.86),(.33,-w*.98),(.42,-w),(.48,-w*.93),(.508,-w*.80)]
    for c in(-.5,0,.5): pr+=[(.515,c*w*1.05-.013-.02),(.515,c*w*1.05-.007),(.500,c*w*1.05-.005),(.500,c*w*1.05+.005),(.515,c*w*1.05+.007)]
    pr+=[(.508,w*.80),(.48,w*.93),(.42,w),(.33,w*.98),(.292,w*.86),(.285,w*.6),(.285,-w*.6),(.292,-w*.86)]
    bm=bmesh.new(); rs=[[bm.verts.new((r*(1-(.018 if r>.5 and abs(z)>w*.55 and i%2 else 0))*math.cos(2*pi*i/n),r*(1-(.018 if r>.5 and abs(z)>w*.55 and i%2 else 0))*math.sin(2*pi*i/n),z)) for i in range(n)] for r,z in pr]
    for a,b in zip(rs,rs[1:]):
        for i in range(n): bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
    me=bm2(bm); me.transform(Q); add(me,'llanta')
    # rin: hondo en ejes traseros, saliente adelante
    f=-.05 if hondo else .075
    lathe([(0,-.12),(.284,-.12),(.284,w*.7),(.298,w*.80),(.306,w*.93),(.292,w*.95),(.276,w*.86),(.268,w*.4),(.258,f-.005),(.236,f+.02),(.150,f+.028),(.145,f+.02),(.03,f+.02)],m,Q,40)
    if dentro: return
    for i in range(10):
        a=2*pi*i/10; c,sn=math.cos(a),math.sin(a); K=Q@Matrix.Rotation(a,4,'Z')
        lathe([(.024,0),(.024,.004),(.0,.005)],'chasis',K@at(.203,0,f+.0235)@Matrix.Scale(1.25,4,(0,1,0)),14)
        lathe([(.017,0),(.017,.03),(.010,.045),(0,.047)],'cromo',K@Matrix.Rotation(pi/10,4,'Z')@at(.143,0,f+.022),8)
    lathe([(.108,f),(.108,f+.05),(.092,f+.065),(.092,f+.10),(.075,f+.118),(0,f+.122)],'cromo' if m=='cromo' else 'chasis',Q,24)

def tractor():
    global G
    G='tractor'
    circ=shapely.Point(0,.515).buffer(.635,64)
    # cabina, camarote y deflector de techo
    S_=P2([(-4.2,1.10),(-4.2,4.03),(-3.3,4.03),(-2.75,3.95),(-2.25,3.82),(-1.85,3.67),(-1.5,3.48),(-1.2,3.25),(-1.0,3.03),(-.86,2.80),(-.60,2.42),(-.36,2.05),(-.30,1.9),(-.30,1.10)],.03)
    F_=P2([(-1.05,1.1),(-1.06,1.9),(-1.03,2.8),(-.985,3.5),(-.95,4.3),(.95,4.3),(.985,3.5),(1.03,2.8),(1.06,1.9),(1.05,1.1)]); L_=P2([(-3.38,-1.06),(-1.35,-1.06),(-.9,-1.02),(-.45,-.93),(.3,-.80),(.3,.80),(-.45,.93),(-.9,1.02),(-1.35,1.06),(-3.38,1.06)],.04)
    I_=P2([(-.93,3.0),(-.93,3.72),(-.62,3.9),(.62,3.9),(.93,3.72),(.93,3.0)],.06)
    def cab(X,Y,Z):
        d=smax(smax(S_(X+.24*Y**2,Z),F_(Y,Z),.26),L_(X,Y)-.02,.12); return smax(d,-np.maximum(I_(Y,Z),X+2.95),.04)
    C=body(cab,(-3.5,-1.2,1.0),(-.1,1.2,4.15),'pintura',tris=15000)
    # cofre con salpicaderas
    H_=P2([(-.55,.76),(-.55,2.04),(-.1,2.005),(.4,1.92),(.85,1.81),(1.12,1.735),(1.22,1.66),(1.33,.76)],.05); W_=P2([(-.6,-.95),(.1,-.88),(.8,-.79),(1.5,-.72),(1.5,.72),(.8,.79),(.1,.88),(-.6,.95)])
    A_=P2([(-.76,.45),(-.78,1.12),(-.62,1.30),(-.3,1.45),(.1,1.51),(.5,1.48),(.9,1.38),(1.2,1.24),(1.30,1.08),(1.32,.87),(.55,.87),(0,.4)],.04,cut=circ); B_=P2([(.45,.3),(1.21,.3),(1.22,1.24),(1.16,1.37),(1.0,1.47),(.75,1.58),(.45,1.66)],.05)
    def cofre(X,Y,Z):
        a=np.abs(Y); h=smax(H_(X+.10*Y**2,Z+.10*Y**2-.035*np.exp(-(Y/.10)**2)),W_(X,Y),.13); g=smax(A_(X+.95*np.maximum(a-.62,0)**2,Z),B_(a,Z),.10); return smin(h,g,.12)
    H=body(cofre,(-.9,-1.35,.35),(1.5,1.35,2.15),'pintura',tris=17000)
    D_=P2([(.63,.44),(.60,.835),(1.40,.835),(1.44,.72),(1.44,.42),(1.36,.30),(.80,.30)],.03,cut=shapely.Point(0,.515).buffer(.63,48))
    def defensa(X,Y,Z): a=np.abs(Y); return smax(D_(X+.10*Y**2+.9*np.maximum(a-.80,0)**2,Z),a-1.215,.10)
    B=body(defensa,(.5,-1.3,.2),(1.55,1.3,.95),'pintura',tris=6000)
    # frente: parrilla cromada, emblema, faros, neblineros
    m=lambda P:[(y,z) for y,z in P]; half=[(0,1.80),(.13,1.775),(.62,1.735),(.68,1.69),(.655,.925),(0,.925)]; out=Polygon(half+[(-a,b) for a,b in half[::-1]]).buffer(-.02).buffer(.02)
    win=[Polygon([(s*.075,.985),(s*.075,1.60),(s*.13,1.645),(s*.575,1.62),(s*.595,1.58),(s*.575,.985)]).buffer(-.02).buffer(.02) for s in(1,-1)]
    pegar([H],out.difference(win[0]).difference(win[1]),'fre','cromo',.03,.05,rim=.03)
    for w in win: pegar([H],w.buffer(.01),'fre','malla',.010,.08)
    esc=Polygon([(-.047,1.735),(0,1.75),(.047,1.735),(.05,1.66),(.03,1.585),(0,1.565),(-.03,1.585),(-.05,1.66)]).buffer(-.008).buffer(.014)
    pegar([H],esc,'fre','cromo',.042,.04,rim=.014); pegar([H],esc.buffer(-.009),'fre','cintaroja',.046,.04,rim=.004)
    for s in(1,-1):
        faro=Polygon([(s*.79,1.0),(s*1.145,1.0),(s*1.165,1.05),(s*1.12,1.235),(s*.81,1.30),(s*.775,1.27)]).buffer(-.02).buffer(.02)
        pegar([H],faro.buffer(.012),'fre','chasis',.004,.05); pegar([H],faro,'fre','faro',.010,.04,uv=(0,0,1,1) if s>0 else (1,0,0,1))
        pegar([B],rp(s*.93-.12,s*.93+.12,.47,.60,.02),'fre','chasis',.005,.05); pegar([B],rp(s*.93-.09,s*.93+.09,.495,.575,.02),'fre','cristal',.012,.05)
        pegar([B],rp(s*.55-.03,s*.55+.03,.52,.58,.008),'fre','hueco',.005,.05); pegar([B],rbx(s*.63-.003,.31,s*.63+.003,.83),'fre','junta',.004,.05)
        for a,z in((.59,.42),(.59,.74),(.66,.42),(.66,.74),(.5,.42)): pegar([B],shapely.Point(s*a,z).buffer(.012,4),'fre','cromo',.008,.05,rim=.006)
    pegar([B],rp(-.34,.34,.70,.78,.03),'fre','hueco',.005,.05); pegar([B],rp(-.13,.13,.43,.63,.015),'fre','chasis',.012,.06,rim=.012); pegar([B],rp(-.05,.05,.49,.57,.01),'fre','hueco',.015,.06)
    # parabrisas
    wq=[(0,2.02),(.5,2.03),(.80,2.045),(.865,2.09),(.835,2.62),(.79,2.70),(.4,2.73),(0,2.735)]; ws=Polygon(wq+[(-a,b) for a,b in wq[::-1]]).buffer(-.03).buffer(.03)
    pegar([C],ws,'fre','goma',.004,.06); pegar([C],ws.buffer(-.035),'fre','cristal',.009,.05)
    for s in(0,1):
        a=[(y,2.075+.012*i) for i,y in enumerate(np.linspace(-.06+s*.55,-.72+s*.66,6))]; pegar([C],LineString(a).buffer(.008),'fre','goma',.028,.05,rim=.014)
    for y in(-.66,-.17,0,.17,.66): pegar([C],rp(y-.05,y+.05,2.93,2.965,.015),'fre','ambar',.022,.05,rim=.02)
    pegar([C],LineString([(-.98,2.80),(-.5,2.835),(0,2.845),(.5,2.835),(.98,2.80)]).buffer(.0035),'fre','junta',.003,.05)
    # costados
    puerta=Polygon(px((362,545),(497,548),(520,575),(534,612),(540,655),(540,742),(522,775),(500,808),(362,810))).buffer(-.02).buffer(.02)
    vent=Polygon(px((379,559),(468,560),(490,580),(508,612),(516,645),(517,672),(480,662),(452,650),(420,643),(379,641))).buffer(-.03).buffer(.03)
    ring=lambda g,w=.004:g.buffer(w).difference(g.buffer(-w)); rx=lambda a,b,c,d,r=.05:(lambda q:rp(q[0][0],q[1][0],q[1][1],q[0][1],r))(px((a,c),(b,d)))
    for d,s in(('der',-1),('izq',1)):
        pegar([C],ring(puerta),d,'junta',.003,.08); pegar([C],vent.buffer(.022),d,'goma',.004,.06); pegar([C],vent,d,'cristal',.009,.06)
        pegar([C],LineString(px((412,559),(412,643))).buffer(.012),d,'goma',.012,.06)
        pegar([C],rx(372,418,752,771,.045),d,'goma',.02,.05,rim=.018); pegar([C],rx(380,410,757,766,.02),d,'chasis',.034,.05,rim=.012)
        pegar([C],ring(rx(167,282,550,698,.08),.003),d,'junta',.003,.08); pegar([C],rx(180,268,561,671,.07),d,'goma',.006,.06); pegar([C],rx(186,262,567,665,.055),d,'cristal',.010,.06)
        pegar([C],ring(rx(172,282,713,782,.07),.003),d,'junta',.003,.08); pegar([C],rx(183,204,738,766,.02),d,'goma',.012,.05,rim=.01); pegar([C],ring(rx(249,268,465,508,.03),.003),d,'junta',.003,.05)
        for L in(((156,418),(156,812)),((304,470),(304,810)),((85,419),(300,419),(330,440),(356,462)),((85,538),(156,538),(304,538))): pegar([C],LineString(px(*L)).buffer(.003),d,'junta',.003,.08)
        for x in(161,287,300):
            for z in range(556,806,16): pegar([C],shapely.Point(px((x,z))[0]).buffer(.006,2),d,'junta',.004,.05)
        # rejilla lateral del cofre y reflejante
        pegar([H],Polygon(px((598,662),(660,676),(684,704),(612,692),(598,686))).buffer(-.01).buffer(.01),d,'malla',.014,.03,rim=.02); pegar([H],rp(.10,.22,1.33,1.365,.012),d,'ambar',.012,.05,rim=.01)
        # estribos con placa antiderrapante
        box(1.20,.16,.60,-1.37,s*.98,.74,'placa',.012); box(1.24,.30,.035,-1.37,s*1.05,1.06,'placa',.008); box(1.24,.36,.04,-1.37,s*1.08,.435,'placa',.008); box(1.24,.34,.035,-1.37,s*1.06,.80,'placa',.008)
        # extensores negros del camarote
        box(.27,.035,2.90,-3.52,s*1.075,2.55,'goma',.012)
        # tanques de diésel
        lathe([(0,0),(.27,0),(.30,.03),(.30,1.57),(.27,1.60),(0,1.60)],'aluminio',at(-3.72,s*.86,.74)@Matrix.Rotation(pi/2,4,'Y'),48); box(1.62,.30,.03,-2.92,s*1.02,1.065,'placa',.006); box(1.62,.24,.03,-2.92,s*1.08,.42,'placa',.006)
        for x in(-3.45,-2.92,-2.4): lathe([(.302,0),(.312,0),(.312,.06),(.302,.06)],'aluminio',at(x,s*.86,.74)@Matrix.Rotation(pi/2,4,'Y'),48); box(.06,.04,.66,x,s*1.18,.75,'aluminio',.006)
        cyl(.05,.05,-2.62,s*.86,1.03,'cromo')
        # espejos: grandes en la puerta, cromados sobre el cofre
        box(.17,.24,.66,-.44,s*1.36,2.17,'pintura',.06,4); box(.012,.19,.40,-.53,s*1.36,2.27,'cristal',.004); box(.012,.19,.15,-.53,s*1.36,1.96,'cristal',.004)
        for z in(1.96,2.36): tube([(-.60,s*.96,z-.02),(-.5,s*1.10,z),(-.44,s*1.26,z)],.018,'goma',poly=True)
        box(.13,.27,.18,.78,s*1.30,1.83,'cromo',.055,4); box(.01,.20,.12,.712,s*1.30,1.83,'cristal',.003); tube([(.85,s*.80,1.62),(.84,s*.93,1.68),(.81,s*1.10,1.80),(.78,s*1.2,1.84)],.020,'goma')
        box(.055,.05,.16,.86,s*.79,1.60,'goma',.015)
        if s>0: tube([(-.38,s*.95,2.05),(-.42,s*1.0,3.1)],.008,'goma',poly=True)
    # logotipo en las dos puertas
    g0=G; G='rotulo'
    for d in('der','izq'): c=px((449,703))[0]; pegar([C],rbx(c[0]-.45,c[1]-.191,c[0]+.45,c[1]+.191),d,'rotulo',.0065,.05,uv=LOGO)
    G=g0
    # escape cromado del lado derecho
    x,y=-1.80,-1.17; lathe([(.135,0),(.14,.01),(.14,1.70),(.135,1.71),(.07,1.715)],'cromo',at(x,y,1.12),36); tube([(x,y,1.0),(x,y,3.72),(x-.005,y,3.88),(x-.05,y,4.0),(x-.13,y,4.07)],.066,'cromo',poly=False,res=7); tube([(x,y,1.15),(x,y+.02,.98),(x-.1,y+.2,.9),(x-.3,y+.5,.9)],.06,'chasis')
    for i in range(16):
        for j in(-.9,-.45,0,.45,.9): a=-pi/2+j; lathe([(.013,0),(.013,.003),(0,.0035)],'hueco',at(x+.1395*math.cos(a),y+.1395*math.sin(a),1.45+i*.075)@Matrix.Rotation(a,4,'Z')@Matrix.Rotation(pi/2,4,'Y'),8)
    # pared trasera: luces, pasamanos, conexiones
    for s in(1,-1):
        lathe([(.075,0),(.075,.012),(.05,.02),(0,.022)],'cromo',at(-3.40,s*.32,2.55)@Matrix.Rotation(-pi/2,4,'Y'),24); tube([(-3.40,s*.96,1.15),(-3.50,s*.96,1.2),(-3.50,s*.96,2.8),(-3.40,s*.96,2.85)],.018,'cromo',poly=True); box(.02,.17,.32,-3.41,s*.24,1.40,'goma',.01)
    box(.05,.12,.10,-3.42,.52,2.2,'chasis',.01)
    for k,(mm,y) in enumerate((('mangroja',.50),('mangazul',.40),('goma',.45))): # espirales de aire y luz hasta la pipa
        A,Z=Vector((-3.46,y,2.12)),Vector((-4.60,y*.5,1.46)); n=16; pts=[]
        for i in range(n*12+1):
            t=i/(n*12); c=A.lerp(Z,t); c.z-=.30*math.sin(pi*t); r=.045*min(1,8*t,8*(1-t)); a=2*pi*n*t; pts.append((c.x+r*.3*math.cos(a),c.y+r*math.cos(a),c.z+r*math.sin(a)))
        tube(pts,.009,mm,res=1,poly=True)
    # bastidor
    for s in(1,-1): box(8.0,.08,.26,-3.35,s*.42,.90,'chasis',.01)
    for x in(-3.9,-4.8,-7.1): box(.12,.8,.2,x,0,.88,'chasis',.02)
    box(1.0,1.0,.03,-4.05,0,1.05,'placa',.006); box(2.3,1.1,.5,-.2,0,.80,'chasis',.05); box(1.6,.9,.45,-2.0,0,.85,'chasis',.03)
    cyl(.075,2.0,0,0,0,'chasis') if 0 else lathe([(.07,0),(.07,2.0)],'chasis',at(0,1.0,.50)@Matrix.Rotation(pi/2,4,'X'),16)
    for s in(1,-1): rueda(0,s*1.04,s=s)
    for x in(-5.30,-6.62):
        lathe([(.08,0),(.08,1.9)],'chasis',at(x,.95,.515)@Matrix.Rotation(pi/2,4,'X'),16); lathe([(.05,-.24),(.2,-.18),(.24,0),(.2,.18),(.05,.24)],'chasis',at(x,0,.55)@Matrix.Rotation(pi/2,4,'Y'),24)
        for s in(1,-1): rueda(x,s*1.075,s=s,hondo=True); rueda(x,s*.745,'chasis',s=s,hondo=True); lathe([(.10,0),(.13,.02),(.13,.18),(.10,.2)],'chasis',at(x+.32,s*.42,.62),20)
    for s in(1,-1): # loderas y guardafangos
        box(.02,.62,.62,-7.30,s*.90,.62,'goma',.004); box(.05,.66,.06,-7.29,s*.90,.95,'cromo',.01); box(.03,.6,.30,-4.63,s*.90,1.02,'goma',.006)
        lathe([(.05,0),(.05,.012),(0,.016)],'calavera',at(-7.36,s*.32,.80)@Matrix.Rotation(-pi/2,4,'Y'),20)
    # quinta rueda
    g=Polygon([(math.cos(a)*.46,math.sin(a)*.46) for a in np.linspace(-pi*.80,pi*.80,40)]+[(-.62,-.22),(-.30,-.045),(-.02,-.045),(-.02,.045),(-.30,.045),(-.62,.22)]).buffer(0)
    shape([[p for p in g.exterior.coords][:-1]],.05,'chasis',at(-5.95,0,1.155),.008); box(.5,.9,.14,-5.95,0,1.09,'chasis',.02)
    for s in(1,-1): box(1.5,.08,.08,-5.95,s*.42,1.06,'chasis',.008)

T0,TL,ZC,RT=-5.02,10.2,2.40,1.0   # frente del tanque, largo, altura del centro y radio
def remolque():
    global G
    G='remolque'; AX=at(T0,0,ZC)@Matrix.Rotation(-pi/2,4,'Y')  # z local hacia atrás
    X=lambda d:T0-d
    # tanque con tapas abombadas, chaqueta central y anillos
    pr=[(RT*math.sin(t),.30*(1-math.cos(t))-.0) for t in np.linspace(0,pi/2,12)]
    lathe(pr+[(RT,4.0)],'pintura',AX,96); lathe([(RT,3.95),(RT+.03,3.99),(RT+.03,6.81),(RT,6.85)],'pintura',AX,96); lathe([(RT,6.8)]+[(RT*math.cos(t),TL-.30+.30*math.sin(t)) for t in np.linspace(0,pi/2,12)],'pintura',AX,96)
    for d in(.34,1.45,2.85,7.75,8.95,9.86): lathe([(RT-.01,d-.075),(RT+.018,d-.06),(RT+.045,d-.03),(RT+.045,d+.03),(RT+.018,d+.06),(RT-.01,d+.075)],'pintura',AX,96)
    for d in(3.98,6.82): lathe([(RT,d-.03),(RT+.045,d-.025),(RT+.045,d+.025),(RT,d+.03)],'pintura',AX,96); lathe([(RT+.044,d-.007),(RT+.049,d-.005),(RT+.049,d+.005),(RT+.044,d+.007)],'junta',AX,96)
    def arco(d0,d1,a0,a1,s,r,m,uv=None,n=None): # parche curvo sobre el tanque; ángulos en metros de arco desde el centro
        bm=bmesh.new(); L=bm.loops.layers.uv.new('UV'); N=n or max(2,round((a1-a0)/.05)); rows=[]
        for i in range(N+1):
            t=(a0+(a1-a0)*i/N)/r; rows.append([bm.verts.new((X(d),s*r*math.cos(t),ZC+r*math.sin(t))) for d in((d1,d0) if s<0 else (d0,d1))])
        for i in range(N):
            f=bm.faces.new((rows[i][0],rows[i][1],rows[i+1][1],rows[i+1][0])); u=uv or (0,0,1,1)
            for l,(p,q) in zip(f.loops,((0,i),(1,i),(1,i+1),(0,i+1))): l[L].uv=(u[0]+p*(u[2]-u[0]),u[1]+q/N*(u[3]-u[1]))
        me=bpy.data.meshes.new('a'); bm.normal_update(); bm.to_mesh(me); bm.free(); add(me,m)
    for s in(1,-1):
        for i,d in enumerate((2.15,4.75,6.05,7.4,9.42)): arco(d-.15,d+.15,-.545,-.495,s,RT+(.034 if 4<d<6.8 else .004),'cintaroja'); arco(d-.45,d-.15,-.545,-.495,s,RT+(.034 if 4<d<6.8 else .004),'cintablanca')
        G='rotulo'
        # rótulo principal al centro de la pipa
        w=2.62; h=w*870/2048; arco(5.4-w/2,5.4+w/2,.16-h/2,.16+h/2,s,RT+.035,'rotulo',LOGO)
        arco(7.02,7.66,-.27,.03,s,RT+.004,'rotulo',SETIQ); arco(1.62,2.68,-.05,.131,s,RT+.004,'rotulo',CAP); arco(1.62,2.68,.17,.612,s,RT+.004,'rotulo',PELI)
        G='remolque'
        # rombos en porta placas
        for d in(3.32,8.36):
            K=at(X(d),s*(RT*.96+.045),ZC-.30)@Matrix.Rotation(-s*.27,4,'X')@(Matrix(((-s,0,0,0),(0,0,s,0),(0,1,0,0),(0,0,0,1))))
            shape([[(0,-.27),(.27,0),(0,.27),(-.27,0)]],.012,'aluminio',K,.003); G='rotulo'; quad(.5,.5,K@Vector((0,0,.016)),(K.to_3x3()@Vector((1,0,0))),(K.to_3x3()@Vector((0,1,0))),'rotulo',ROMBO); G='remolque'
        # travesaños del bastidor: placa inferior y banda reflejante
        box(10.3,.10,.10,X(5.0),s*.62,1.23,'pintura',.012); box(3.0,.05,.10,X(.85),s*1.18,1.21,'pintura',.008)
        for i in range(5): box(.30,.004,.055,X(-.45+i*.58),s*1.207,1.21,'cintaroja',0); box(.27,.004,.055,X(-.16+i*.58),s*1.207,1.21,'cintablanca',0)
        for d in(.5,1.45,2.85,3.98,5.4,6.82,7.75,8.95,9.7): # cunas
            shape([[(-.62,0),(.62,0),(.62,.42),(.35,.13),(0,.03),(-.35,.13),(-.62,.42)]],.05,'pintura',at(X(d)-.025,0,1.27)@Matrix(((0,0,1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1))),.004) if s>0 else None
        # guarda lateral con cinta
        for z in(.98,.60):
            box(2.62,.045,.075,X(6.28),s*1.14,z,'pintura',.006)
            for i in range(8): box(.165,.003,.05,X(5.10+i*.327),s*1.164,z,'cintaroja' if i%2==0 else 'cintablanca',0)
        for d in(4.98,6.28,7.58): box(.05,.05,.85,X(d),s*1.13,.95,'pintura',.006); box(.044,.50,.044,X(d),s*.86,1.33,'pintura',.006)
        # patines de apoyo recogidos
        box(.13,.13,.72,X(3.45),s*.72,.98,'pintura',.01); box(.10,.10,.34,X(3.45),s*.72,.55,'pintura',.008); box(.105,.105,.10,X(3.45),s*.72,.52,'goma',.002); box(.26,.28,.03,X(3.45),s*.72,.37,'pintura',.006); tube([(X(3.45),s*.66,1.1),(X(4.1),s*.55,1.2)],.03,'pintura',poly=True); tube([(X(3.45),s*.72,.72),(X(4.2),s*.60,1.2)],.025,'pintura',poly=True)
        # salpicaderas de aluminio y lodera
        a=[(1.86*math.copysign(1,-math.cos(t))*0+(-math.cos(t))*1.0,.62*max(0,math.sin(t))) for t in np.linspace(.12,pi-.12,9)]
        pr2=[(-1.27,.86),(-1.22,1.02),(-1.10,1.12),(-.93,1.165),(.93,1.165),(1.10,1.12),(1.22,1.02),(1.27,.86)]
        c=X(9.05); L2=LineString(pr2).buffer(.008,cap_style=2); shape([[q for q in L2.exterior.coords][:-1]],.62,'aluminio',at(c,s*.925+.31,0)@Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1))),0)
        for i in range(3): box(.30,.003,.05,c+.6-i*.6,s*1.238,1.150,'cintaroja',0)
        for d in(8.41,9.69): rueda(X(d),s*1.075,'rin',s=s,hondo=True); rueda(X(d),s*.745,'rin',s=s,hondo=True); lathe([(.10,0),(.13,.02),(.13,.2),(.10,.22)],'chasis',at(X(d)-.30,s*.42,.62),20)
        box(.015,.60,.62,X(10.42),s*.92,.52,'rin',.004)
        # pasarela superior
        box(3.0,.035,.16,X(5.4),s*.50,ZC+RT+.10,'pintura',.006)
        for d in(3.99,4.69,5.4,6.11,6.81): box(.046,.024,.20,X(d),s*.50,ZC+RT*.93+.03,'pintura',.005)
        # parte trasera: caja de luces, defensa con cinta y banderines
        box(.10,.56,.26,X(10.44),s*.93,.98,'pintura',.012)
        for y in(.82,1.02): lathe([(.062,0),(.062,.012),(.045,.02),(0,.023)],'calavera',at(X(10.49),s*y,1.02)@Matrix.Rotation(-pi/2,4,'Y'),24); lathe([(.07,0),(.07,.008),(.062,.010)],'goma',at(X(10.488),s*y,1.02)@Matrix.Rotation(-pi/2,4,'Y'),24)
        lathe([(.04,0),(.04,.012),(0,.018)],'ambar',at(X(6.93),s*(RT+.02),ZC-.14)@Matrix.Rotation(-s*pi/2,4,'X'),16); box(.10,.08,.36,X(10.40),s*.55,.78,'pintura',.008)
        me=bpy.data.meshes.new('b'); me.from_pydata([(X(10.44),s*1.22,.90),(X(10.44),s*1.22,.72),(X(10.44),s*1.50,.81),(X(10.45),s*1.22,.90),(X(10.45),s*1.22,.72),(X(10.45),s*1.50,.81)],[],[(0,1,2),(5,4,3),(0,2,5,3),(2,1,4,5)]); 
        bm=bmesh.new(); bm.from_mesh(me); add(bm2(bm),'cintaroja',smooth=False)
        K=at(X(10.30),s*.42,1.42)@Matrix(((0,0,-1,0),(-1,0,0,0),(0,1,0,0),(0,0,0,1))); shape([[(0,-.27),(.27,0),(0,.27),(-.27,0)]],.012,'aluminio',K,.003); G='rotulo'; quad(.5,.5,K@Vector((0,0,.016)),(0,-1,0),(0,0,1),'rotulo',ROMBO); G='remolque'
    # frente y placa inferior
    box(.05,.26,.30,-4.63,.225,1.40,'pintura',.01)
    box(3.0,2.32,.05,X(.85),0,1.245,'pintura',.01); lathe([(.045,0),(.045,.1)],'chasis',at(-5.95,0,1.13),16)
    for d in(8.41,9.69): lathe([(.075,0),(.075,1.9)],'chasis',at(X(d),.95,.515)@Matrix.Rotation(pi/2,4,'X'),16)
    for s in(1,-1): box(2.5,.10,.30,X(8.98),s*.42,1.05,'pintura',.012)
    box(.12,2.44,.11,X(10.46),0,.62,'pintura',.012)
    for i in range(9): box(.004,.22 if i%2==0 else .30,.06,X(10.523),-1.06+i*.265,.62,'cintaroja' if i%2==0 else 'cintablanca',0)
    box(.10,1.10,.42,X(10.36),0,1.12,'pintura',.012)
    lathe([(.05,0),(.05,.04)],'chasis',at(X(10.4),.32,1.17)@Matrix.Rotation(-pi/2,4,'Y'),16); lathe([(.035,0),(.035,.06),(.02,.07)],'mangroja',at(X(10.4),.20,1.17)@Matrix.Rotation(-pi/2,4,'Y'),16); lathe([(.035,0),(.035,.06),(.02,.07)],'mangazul',at(X(10.4),.44,1.17)@Matrix.Rotation(-pi/2,4,'Y'),16)
    shape([[(-.24,0),(.24,0),(.15,.17),(-.15,.17)]],.10,'pintura',at(X(9.98),0,ZC+RT-.035)@Matrix(((0,0,-1,0),(-1,0,0,0),(0,1,0,0),(0,0,0,1))),.006)
    for y in(-.1,0,.1): lathe([(.028,0),(.028,.012),(0,.018)],'calavera',at(X(10.08),y,ZC+RT+.09)@Matrix.Rotation(-pi/2,4,'Y'),14)
    # tubería y válvulas de descarga, al costado derecho
    tube([(X(4.2),-.35,1.12),(X(4.9),-.35,1.06),(X(5.6),-.42,1.02),(X(7.3),-.42,1.02),(X(7.8),-.30,1.12)],.075,'pintura')
    for i in range(3):
        x=X(5.55+i*.55); tube([(x,-.40,1.02),(x,-.62,1.0),(x,-.80,.92),(x,-.93,.86)],.06,'pintura'); lathe([(.095,0),(.095,.03),(.075,.035),(.075,.10),(.09,.105),(.09,.14),(.06,.15),(0,.15)],'aluminio',at(x,-.92,.865)@Matrix.Rotation(pi/2+.35,4,'X'),24); box(.16,.02,.03,x+.03,-1.0,.98,'mangroja',.005)
    box(1.0,.5,.36,X(6.2),.72,.86,'pintura',.015); box(.92,.01,.28,X(6.2),.975,.86,'aluminio',.004)
    # domos: tres bocas de carga
    for d in(4.45,5.4,6.35):
        lathe([(.27,0),(.27,.07),(.29,.075),(.29,.10),(.25,.125),(0,.14)],'aluminio',at(X(d),0,ZC+RT+.015),32); box(.42,.05,.03,X(d),0,ZC+RT+.16,'aluminio',.006)
        for i in range(6): a=i*pi/3+.3; cyl(.018,.04,X(d)+.255*math.cos(a),.255*math.sin(a),ZC+RT+.11,'chasis',.002,8)
    box(2.9,.32,.02,X(5.4),.31,ZC+RT-.005,'placa',.003); box(2.9,.32,.02,X(5.4),-.31,ZC+RT-.005,'placa',.003)
    # tapa trasera: rótulo
    G='rotulo'; tr=lambda w,h,z,uv,y=0:tapa(w,h,z,uv,y)
    def tapa(w,h,z,uv,y=0):
        n=16; V=[];F=[];U=[]
        for j in range(n+1):
            for i in range(n+1):
                a=y+w*(i/n-.5); b=z+h*(j/n-.5); r=min(.9999,math.hypot(a,b)/RT); V.append((X(TL-.30+.30*math.sqrt(1-r*r)+.005),-a,ZC+b)); U.append((uv[0]+i/n*(uv[2]-uv[0]),uv[1]+j/n*(uv[3]-uv[1])))
                if i<n and j<n: k=j*(n+1)+i; F.append((k,k+1,k+n+2,k+n+1))
        me=bpy.data.meshes.new('t'); me.from_pydata(V,[],F); l=me.uv_layers.new(name='UV')
        for p in me.polygons:
            for q in p.loop_indices: l.data[q].uv=U[me.loops[q].vertex_index]
        add(me,'rotulo')
    tapa(1.45,1.45*870/2048,.34,LOGO); tapa(.92,.92*372/892,-.22,PELI); tapa(.92,.92*152/892,-.53,CAP)
    quad(.30,.15,(X(10.415),-.36,1.10),(0,-1,0),(0,0,1),'rotulo',PLACA)

if os.path.basename(sys.argv[0])=='camion.py':
    tractor(); remolque()
    for g,l in GR.items():
        for o in l:
            if o.get('k'): continue
            bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(42)); o.select_set(False)
    bpy.ops.object.select_all(action='DESELECT')
    for g,l in GR.items():
        dg=bpy.context.evaluated_depsgraph_get()
        for o in l:
            if o.modifiers: me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
            o.select_set(True)
        bpy.context.view_layer.objects.active=l[0]; bpy.ops.object.join(); o=bpy.context.view_layer.objects.active; o.name=g; o.data.name=g; OB[g]=o; o.select_set(False); print(g,len(o.data.polygons),'caras',sum(len(p.vertices)-2 for p in o.data.polygons),'tri')
    me=bpy.data.meshes.new('piso'); me.from_pydata([(-90,-90,0),(90,-90,0),(90,90,0),(-90,90,0)],[],[(0,1,2,3)]); add(me,'asfalto' if 'asfalto' in MAT else 'gris',smooth=False).name='pisoprueba'
    vd=bpy.data.objects.new('vidrio',bpy.data.meshes.new('v')); sc.collection.objects.link(vd)
    luz(); bpy.ops.wm.save_as_mainfile(filepath=S+'log.blend')
