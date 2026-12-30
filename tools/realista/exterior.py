# Exterior de la estación: faldón perimetral, tótem elevado, tienda, patio y calle. Reutiliza modelo.py y la isla ya calculada (lm.blend).
# Medidas del manual Pemex Nivel 2: tótem pág. 10 a 33, faldón pág. 93 a 108.
import os,sys
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'modelo.py')).read())
from shapely.geometry import Polygon,box as rbx,LineString
from shapely import affinity
AG=json.load(open(DC+'aguila.json'))
mat('tabletas',tex=DC+'tabletas.jpg',r=.3,em='#ffffff',es=.45); mat('acrilico',c='#f4f5f5',r=.3,em='#ffffff',es=.3); mat('rojoluz',c='#e12627',r=.32,em='#e12627',es=.2); mat('junta',c='#b4b7b9',r=.6); mat('lamina',c='#b9bbb9',r=.6); mat('metal',c='#aeb3b8',r=.38,m=.9)
mat('patio',c='#8f8c86',r=.75); mat('asfalto',c='#4a4a4b',r=.85); mat('pasto',c='#5d7033',r=.95); mat('grava',c='#a8a49a',r=.9); mat('banqueta',c='#b5b2aa',r=.85); mat('pinta',c='#e4e2da',r=.7); mat('pintaam',c='#e2a713',r=.65); mat('agave',c='#6b8f7a',r=.5); mat('barda',c='#e9e6df',r=.85); mat('tinta',c='#0f1011',r=.5)
def contours(g):
    o=[]
    for p in getattr(g,'geoms',[g]):
        if p.is_empty or p.geom_type!='Polygon' or p.area<1e-4: continue
        for r in(p.exterior,*p.interiors): o.append([q for q in r.simplify(.0012).coords][:-1])
    return o
def solid(g,depth,m,mx,bevel=0): return shape(contours(g),depth,m,mx,bevel,1)
def eagle(k,s,x,y): # s: metros por unidad; (x,y): borde derecho y borde inferior de la gota
    return affinity.translate(affinity.scale(affinity.translate(Polygon(AG[k][0]).buffer(0),-262.905,-292.644),s,-s,origin=(0,0)),x,y)
at=lambda x,y,z=0:Matrix.Translation((x,y,z))
def word(w,mx,depth,m='acrilico',bev=.004): return shape([[(a*w,(b-.0884)*w) for a,b in c] for c in PMX],depth,m,mx,bev,2)  # centrada en altura

def faldon(W=22.3,D=12.0,H=5.3,B=Matrix(),LX=(-9.4,-5.6,-1.9,1.9,5.6,9.4),LY=(-4,0,4)):
    global G,M
    G='techo'; M=B; NJ=round(W/.6027)
    # plafón liso con juntas y luminarias
    quad(W-.12,D-.12,(0,0,H+.012),(-1,0,0),(0,1,0),'techo')
    for i in range(1,NJ): quad(.008,D-.14,(-W/2+i*W/NJ,0,H+.010),(-1,0,0),(0,1,0),'junta')
    for x in LX:
        for y in LY: shape([rr(.62,.62,.03),rr(.54,.54,.02)[::-1]],.03,'blanco',at(x,y,H-.022),.003); quad(.55,.55,(x,y,H-.006),(-1,0,0),(0,1,0),'lampara')
    # frente bajo negro ("pecho de paloma"), de 15 cm
    shape([rr(W,D,.12,6),rr(W-.2,D-.2,.05,6)[::-1]],.17,'negro',at(0,0,H-.03),.006)
    z0=H+.155; hh=.823; out=.475
    shape([rr(W+.06,D+.06,.14,8),rr(W-.1,D-.1,.1,8)[::-1]],.022,'led',at(0,0,H+.1385))
    # capa negra continua: se ve en las cuatro esquinas y entre paneles; el radio crece de abajo hacia arriba
    def ring(off,m,flip=False):
        bm=bmesh.new(); N=14; rows=[]
        for j in range(7):
            t=j/6; rows.append([bm.verts.new((x,y,z0+t*hh)) for x,y in rr(W+2*(out*t-off),D+2*(out*t-off),.25+.35*t,N)])
        for a,b in zip(rows,rows[1:]):
            for i in range(len(a)): k=(i+1)%len(a); bm.faces.new((a[i],a[k],b[k],b[i])[::-1] if flip else (a[i],a[k],b[k],b[i]))
        me=bpy.data.meshes.new('r'); bm.to_mesh(me); bm.free(); add(me,m)
    ring(.028,'negro'); ring(.09,'gris',True)
    zt=z0+hh; shape([rr(W+2*out-.05,D+2*out-.05,.6,14),rr(W+2*out-.2,D+2*out-.2,.52,14)[::-1]],.014,'negro',at(0,0,zt-.006),.003)
    # cubierta de lámina, con pendiente al centro
    V=[];Fc=[]; k=int((W+.06)/.3)
    for i in range(k+1):
        x=-(W+.06)/2+i*(W+.06)/k
        for dx,dz in((0,0),(.05,.045),(.09,.045),(.14,0)):
            for y,s in((-(D+.06)/2,0),(0,.16),((D+.06)/2,0)): V.append((min(x+dx,(W+.06)/2),y,H+.6+dz+s*.8))
    m3=len(V)//3
    for i in range(m3-1):
        for q in(0,1): Fc.append((3*i+q,3*i+3+q,3*i+4+q,3*i+1+q))
    me=bpy.data.meshes.new('c'); me.from_pydata(V,[],Fc); add(me,'lamina',smooth=False)
    # paneles verdes, 95 cm de alto en el plano inclinado
    P=.95; sl=math.tan(math.radians(30))
    def endcut(L):
        o=[(-L/2,P)]; u0=(P-.2)*sl
        for i in range(9): a=math.radians(60-60*i/8); o.append((-L/2+u0+.4*(math.sin(math.radians(60))-math.sin(a)),.4*(1-math.cos(a))))
        return o
    c30,s30=math.cos(math.radians(30)),.5
    for L,base in((W,at(0,-D/2,z0)),(D,at(W/2,0,z0)@Matrix.Rotation(pi/2,4,'Z')),(W,at(0,D/2,z0)@Matrix.Rotation(pi,4,'Z')),(D,at(-W/2,0,z0)@Matrix.Rotation(-pi/2,4,'Z'))):
        M=B@base; P3=Matrix(((1,0,0,0),(0,-s30,-c30,0),(0,c30,-s30,0),(0,0,0,1)))   # x: derecha, y: hacia arriba del panel, z: hacia afuera
        mid=[2.65,2.65,L-9.9-4*2.65-.14,2.65,2.65] if L>20 else [L-4*3.3-.08,3.3] if L>14 else [L-3*3.3-3*.02] if L>10 else None
        xs=[(0,3.3),(3.32,6.62)]; a=6.64
        for w in mid or[]: xs.append((a,a+w)); a+=w+.02
        if mid: xs.append((L-3.3,L))
        else: xs=[(0,3.3),(3.32,L)]
        cut=endcut(L); body=Polygon(cut+[(-x,y) for x,y in reversed(cut)])
        for i,(a,b) in enumerate(xs):
            g=body.intersection(rbx(a-L/2,-.01,b-L/2,P+.01)); solid(g,.016,'verde',P3@at(0,0,-.012),.0025)
        s=.0170; r=-L/2+3.3-.75; bt=(292.644-275.4)*s; win=rbx(-L/2,.004,L/2,P-.004)
        solid(eagle('white',s,r,-bt).intersection(win),.012,'acrilico',P3@at(0,0,.003)); solid(eagle('red',s,r,-bt).intersection(win),.017,'rojoluz',P3@at(0,0,.003))
        word(2.65,P3@at(-L/2+3.62,P/2,.003),.06)
    M=Matrix()

def outline(mirror=False):
    # contorno del tótem (m): 3.64 de ancho, de 0.50 a 12.48 de alto, cantos a 15°
    t=math.tan(math.radians(15)); p=[(-1.82,12.48),(1.82,12.48-3.64*t),(1.82,.5),(-1.82,.5+3.64*t)]; R=[.085,.92,.085,.92]; o=[]
    for i in range(4):
        a,b,c=Vector(p[i-1]),Vector(p[i]),Vector(p[(i+1)%4]); u,v=(a-b).normalized(),(c-b).normalized(); th=u.angle(v); d=R[i]/math.tan(th/2); q=(u+v).normalized(); ce=b+q*(R[i]/math.sin(th/2)); p0,p1=b+u*d-ce,b+v*d-ce
        a0=math.atan2(p0.y,p0.x); da=(math.atan2(p1.y,p1.x)-a0+pi)%(2*pi)-pi; k=6 if R[i]<.2 else 18
        o+=[(ce.x+R[i]*math.cos(a0+da*j/k),ce.y+R[i]*math.sin(a0+da*j/k)) for j in range(k+1)]
    g=Polygon(o); return affinity.scale(g,-1,1,origin=(0,0)) if mirror else g
TX0,TY0,TR=22.0,-16.0,-15
def totem():
    global G,M
    G='totem'; base=at(TX0,TY0,.16)@Matrix.Rotation(math.radians(TR),4,'Z'); FR=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))  # frente: mira a −Y
    M=base; g=outline()
    solid(g.buffer(-.07),.25,'tinta',FR@at(0,0,-.125),0)
    # base (zócalo) metálica y remate negro de 20 cm
    box(3.42,.36,2.0,0,0,1.1,'metal',.012,2); box(3.46,.42,.2,0,0,.1,'negro',.008)
    for s,z,h in((-1,6.55,9.3),(1,5.6,9.6)): box(.035,.2,h,s*1.765,0,z,'led',0)
    t15=math.tan(math.radians(15)); line=Polygon([(-2,7.51+.18*t15),(2,7.51-3.82*t15),(2,20),(-2,20)])
    for k in(0,1):
        M=base@Matrix.Rotation(k*pi,4,'Z'); g=outline(k==1); F=FR@at(0,0,.125)
        solid(g,.13,'negro',F,.012); ins=g.buffer(-.035); S1=FR@at(0,0,.255)
        ln=line if k==0 else affinity.scale(line,-1,1,origin=(0,0))
        solid(ins.intersection(ln).buffer(-.002),.006,'tinta',S1,.0015); solid(ins.difference(ln).buffer(-.002),.006,'verde',S1,.0015)
        s=.03707; win=ins.buffer(-.008)
        solid(eagle('white',s,1.33,9.165).intersection(win),.010,'acrilico',S1@at(0,0,.004)); solid(eagle('red',s,1.33,9.165).intersection(win),.016,'rojoluz',S1@at(0,0,.004))
        word(2.88,S1@at(-1.44,8.47+.2375,.004),.045)
        for i in range(6):
            z=8.27-.8*i-.35; shape([rr(2.94,.76,.02,4,0,z),rr(2.86,.68,.006,2,0,z)[::-1]],.022,'negro',S1@at(0,0,.004),.004)
            quad(2.88,.70,(0,-.2665,z),(1,0,0),(0,0,1),'tabletas',(0,1-(i+1)/6+.0015,1,1-i/6-.0015))
        # juntas del panel de registro
        for x in(-1.47,1.47): solid(rbx(x-.006,.3,x+.006,3.47).intersection(win),.003,'tinta',S1@at(0,0,.0045))
        solid(rbx(-1.47,2.3,1.47,2.312).intersection(win),.003,'tinta',S1@at(0,0,.0045))
        for x in(-1.35,1.35):
            for z in(2.2,3.38):
                if win.contains(rbx(x-.02,z-.02,x+.02,z+.02)): lathe([(.013,0),(.013,.003),(.008,.005)],'acero',S1@at(x,z,.005),12)
    M=Matrix()

def agave(x,y,z,s):
    n=random.randint(20,26); V=[];Fc=[]
    for i in range(n):
        a=i*2.39996+random.uniform(-.1,.1); q=i/n; el=math.radians(18+66*q); L=s*(.75+.35*(1-q))*random.uniform(.9,1.1); w0=s*.085; k=len(V); r=.05*s; zz=z+.02
        for j in range(7):
            t=j/6; e=el-.35*t*t; cx,cz=r+L*t*math.cos(e),zz+L*t*math.sin(e)+.04*s; w=w0*(.55+1.5*t if t<.35 else 1.075*(1-((t-.35)/.65)**1.8))+.002
            for u,dz in((-1,.35),(0,0),(1,.35)): X=cx-math.sin(e)*dz*w; Z=cz+math.cos(e)*dz*w; V.append((x+X*math.cos(a)-u*w*math.sin(a),y+X*math.sin(a)+u*w*math.cos(a),Z))
            if j:
                for u in(0,1): b=k+3*j+u; Fc.append((b-3,b-2,b+1,b))
    me=bpy.data.meshes.new('a'); me.from_pydata(V,[],Fc); o=add(me,'agave'); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.012*s; return o
def jardinera(x,y,w,d,r,n,s=.6,yel=False):
    shape([rr(w,d,r,8),rr(w-.3,d-.3,max(.02,r-.15),8)[::-1]],.16,'banqueta',at(x,y,0),.015); shape([rr(w-.29,d-.29,max(.02,r-.15),8)],.02,'grava',at(x,y,.10))
    for px,py,ss in n: agave(x+px,y+py,.12,ss)
def entorno2():
    global G,M
    G='jardin'
    jardinera(TX0,TY0,6.2,2.6,.9,[(-2.4,-.5,.62),(-2.3,.6,.5),(2.45,.45,.6),(2.35,-.6,.48),(-1.2,-.95,.4),(.2,-.98,.46),(1.35,-.92,.38),(-.7,.95,.44),(.9,.93,.5)])
    jardinera(1,-20,11,1.6,.7,[(-4.6+i*1.32+random.uniform(-.2,.2),random.uniform(-.25,.25),random.uniform(.4,.66)) for i in range(8)])
    jardinera(25.9,-9.6,1.5,5.2,.65,[(random.uniform(-.2,.2),-1.9+i*1.25,random.uniform(.42,.62)) for i in range(4)])
    # banquetas con rampas en los accesos
    B=lambda x0,x1,y0,y1:shape([rr(x1-x0,y1-y0,.12,4)],.15,'banqueta',at((x0+x1)/2,(y0+y1)/2,0),.02)
    B(-60,-15,-23.4,-21.2); B(-4.8,6.8,-23.4,-21.2); B(16.2,29.4,-23.4,-21.2); B(27.2,29.4,-21.1,-6.5); B(27.2,29.4,4,60); B(-60,29.4,-38,-35.6); B(38.4,40.6,-60,60)
    # bardas del predio
    for x0,x1,y0,y1 in((-19.2,-19,-19,17.2),(-19.2,27,17,17.2)): box(x1-x0,y1-y0,2.2,(x0+x1)/2,(y0+y1)/2,1.1,'barda',0); box(x1-x0+.1,y1-y0+.1,.07,(x0+x1)/2,(y0+y1)/2,2.23,'gris',0)
    # equipos en la azotea de la tienda
    G='tienda'; quad(21,6,(1,13,4.3),(1,0,0),(0,1,0),'lamina')
    for y in(9.97,16.0): box(21.2,.2,.4,1,y,4.5,'muro',0)
    for x in(-9.4,11.4): box(.2,6,.4,x,13,4.5,'muro',0)
    for x,y in((-5,12.2),(-2.2,12.2),(5.6,13.4)): box(1.5,.95,.95,x,y,4.85,'lamina',.03); shape([rr(.8,.8,.39,8)],.03,'gris',at(x,y,5.32)); box(1.3,.02,.6,x,y-.48,4.85,'gris',0)
    # pintura sobre el piso
    G='pintura'; q=lambda w,h,x,y,m,a=0:quad(w,h,(x,y,.006),(math.cos(a),math.sin(a),0),(-math.sin(a),math.cos(a),0),m)
    def flecha(x,y,a):
        c,s=math.cos(a),math.sin(a); p=[(-.13,-1),(.13,-1),(.13,.35),(.45,.35),(0,1.15),(-.45,.35),(-.13,.35)]; me=bpy.data.meshes.new('f'); me.from_pydata([(x+u*c-v*s,y+u*s+v*c,.006) for u,v in p],[],[(0,1,2,6),(3,4,5)]); add(me,'pintaam',smooth=False)
    for x in(-11.1,-3.7,3.7,11.1): flecha(x,-9.6,0)
    flecha(-10,-19.4,0); flecha(11.5,-19.4,pi); flecha(24.5,-1.3,pi/2)
    for i in range(24): q(2.4,.14,-56+i*4.6,-29.5,'pinta')
    for x0,x1 in((-60,29.4),): q(x1-x0,.12,(x0+x1)/2,-24.0,'pinta'); q(x1-x0,.12,(x0+x1)/2,-35.0,'pinta')
    for i in range(20): q(2.4,.14,33.9,-20+i*4.6,'pinta',pi/2)
    for i in range(8): q(.45,2.6,30.4+i*1.0,-22.2,'pinta')
    # suelos
    G='patio'; quad(46,38,(4,-2,0),(1,0,0),(0,1,0),'patio',(0,0,46/2.4,38/2.4))
    def ring(m,x0,x1,y0,y1,z=0):
        me=bpy.data.meshes.new('s'); me.from_pydata([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[],[(0,1,2,3)]); add(me,m,smooth=False)
    G='calle'
    for r in((-76,84,-35.6,-21),(-76,-19,-21,17),(27,38.4,-21,78),(27,38.4,-82,-35.6),(40.6,84,-21,17)): ring('asfalto',*r)
    for r in((-76,27,17,78),(-76,27,-82,-38),(40.6,84,-82,-35.6),(40.6,84,17,78)): ring('pasto',*r)
if os.path.basename(sys.argv[0])=='exterior.py':
    faldon(); totem(); tienda(); entorno2(); vidrio(); juntar()
    for g in('techo','totem','jardin'):
        o=OB[g]; bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40)); o.select_set(False)
    with bpy.data.libraries.load(S+'lm.blend') as (a,b): b.objects=['isla']
    o=b.objects[0]; sc.collection.objects.link(o); OB['isla']=o; copias(); luz(); bpy.ops.wm.save_as_mainfile(filepath=S+'ext.blend')
