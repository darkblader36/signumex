# Zona de dispensarios realista. Unidades en metros, Z arriba; en la web: x=X, y=Z, z=-Y
import bpy, bmesh, json, math, random, sys, os
from mathutils import Matrix, Vector
S=__import__('os').environ['TRABAJO']+'/'; DC=S+'dc/'; TX=S+'tx/'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; random.seed(7); pi=math.pi
col=lambda h:tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/255/12.92 for i in(1,3,5))+(1,)
MAT={}
def img(p,data=False):
    i=bpy.data.images.load(p,check_existing=True)
    if data:i.colorspace_settings.name='Non-Color'
    return i
def mat(n,c='#ffffff',r=.5,m=0,tex=None,rtex=None,ntex=None,ns=1,em=None,es=0,scale=1):
    k=bpy.data.materials.new(n); k.use_nodes=True; t=k.node_tree; b=t.nodes['Principled BSDF']; MAT[n]=k
    b.inputs['Base Color'].default_value=col(c); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m
    def T(p,d=False):
        x=t.nodes.new('ShaderNodeTexImage'); x.image=img(p,d); u=t.nodes.new('ShaderNodeUVMap'); u.uv_map='UV'; t.links.new(u.outputs[0],x.inputs[0]); return x
    if tex: t.links.new(T(tex).outputs[0],b.inputs['Base Color'])
    if em:
        b.inputs['Emission Color'].default_value=col(em); b.inputs['Emission Strength'].default_value=es
        if tex: t.links.new(T(tex).outputs[0],b.inputs['Emission Color'])
    return k
for a in [('negro','#17181a',.42),('plastico','#1b1c1e',.55),('brillo','#0c0d0e',.12),('verde','#009d51',.34),('verdeplas','#0a8f4c',.4),('rojoplas','#cf2220',.38),('rojo','#c4161a',.25),
  ('alu','#c9ccd0',.33,.95),('acero','#a9adb2',.24,1),('hule','#101011',.62),('blanco','#eeefef',.5),('letras','#f4f5f5',.35),('amarillo','#e9ac10',.48),('techo','#e9ebec',.4,.0),('muro','#e6e3dc',.8),('hueco','#050506',.8),('pisotienda','#d8d5ce',.25),('gris','#7d8288',.5,.3),('azul','#1b3f9e',.35)]: mat(*a)
mat('led',c='#2fc968',em='#3dff7c',es=2.5); mat('lampara',c='#ffffff',em='#fff6e8',es=14); mat('luztienda',c='#ffffff',em='#fff3df',es=9)
mat('lcd',tex=DC+'lcd.jpg',r=.2,em='#ffffff',es=.5); mat('panel',tex=DC+'panel.jpg',r=.25,em='#ffffff',es=.35)
for n,r in(('productos',.3),('tapa',.32),('teclado',.35),('extintor',.4),('senales',.42),('agua',.4),('aceite',.35)): mat(n,tex=DC+n+'.jpg',r=r)
mat('paleta',tex=DC+'paleta.png',r=.5)
mat('concreto',tex=TX+'concrete_floor_worn_001_g.jpg',r=.8); mat('piso',tex=TX+'granular_concrete_g.jpg',r=.75)
GR={}; G='isla'; M=Matrix()
def add(me,m,uv=None,smooth=True):
    if not me.materials: me.materials.append(MAT[m])
    if not me.uv_layers:
        l=me.uv_layers.new(name='UV')
        for p in me.polygons:
            n=p.normal; a=max(range(3),key=lambda i:abs(n[i]))
            for i in p.loop_indices:
                c=M@me.vertices[me.loops[i].vertex_index].co; l.data[i].uv=((c.y,c.z),(c.x,c.z),(c.x,c.y))[a]
    else: me.uv_layers[0].name='UV'
    me.transform(M); 
    if M.determinant()<0: me.flip_normals()
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(m,me); sc.collection.objects.link(o); GR.setdefault(G,[]).append(o); return o
def bm2(bm,n='m'):
    me=bpy.data.meshes.new(n); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); return me
def box(sx,sy,sz,x,y,z,m,b=.006,seg=2,rot=None):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=(sx,sy,sz),verts=bm.verts)
    if b: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(b,.49*min(sx,sy,sz)),segments=seg,profile=.5,affect='EDGES')
    me=bm2(bm)
    if rot: me.transform(rot)
    me.transform(Matrix.Translation((x,y,z))); return add(me,m)
def quad(w,h,o,right,up,m,uv=(0,0,1,1)):
    o,r,u=Vector(o),Vector(right)*w/2,Vector(up)*h/2; me=bpy.data.meshes.new('q'); me.from_pydata([o-r-u,o+r-u,o+r+u,o-r+u],[],[(0,1,2,3)]); l=me.uv_layers.new(name='UV')
    for i,c in enumerate(((uv[0],uv[1]),(uv[2],uv[1]),(uv[2],uv[3]),(uv[0],uv[3]))): l.data[i].uv=c
    return add(me,m,smooth=False)
face=lambda w,h,x,y,z,m,uv=(0,0,1,1):quad(w,h,(x,y,z),(0,1,0),(0,0,1),m,uv)   # calcomanía mirando a +X
def curvemesh(cu):
    o=bpy.data.objects.new('t',cu); sc.collection.objects.link(o); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); 
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
    me.materials.clear(); return me
def shape(cs,depth,m,mx,bevel=0,seg=2):
    # contornos 2D (con huecos) extruidos; el plano XY local se coloca con mx
    cu=bpy.data.curves.new('s','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=max(0,depth/2-bevel); cu.bevel_depth=bevel; cu.bevel_resolution=seg; cu.offset=-bevel
    for c in cs:
        s=cu.splines.new('POLY'); s.points.add(len(c)-1); s.use_cyclic_u=True
        for p,(a,b) in zip(s.points,c): p.co=(a,b,0,1)
    me=curvemesh(cu); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); me=bm2(bm); me.transform(Matrix.Translation((0,0,depth/2))); me.transform(mx); return add(me,m)
FX=lambda x,y=0,z=0:Matrix(((0,0,1,x),(1,0,0,y),(0,1,0,z),(0,0,0,1)))  # local x→Y, y→Z, z→X
def rr(w,h,r,n=6,cx=0,cy=0):
    o=[]
    for k,(a,b) in enumerate(((w/2-r,h/2-r),(-w/2+r,h/2-r),(-w/2+r,-h/2+r),(w/2-r,-h/2+r))):
        for i in range(n+1): t=(k+i/n)*pi/2; o.append((cx+a+r*math.cos(t),cy+b+r*math.sin(t)))
    return o
def tube(pts,r,m,radii=None,res=5,u=8,poly=False):
    cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=res; cu.use_fill_caps=True; cu.resolution_u=u
    s=cu.splines.new('POLY' if poly else 'NURBS'); s.points.add(len(pts)-1)
    for i,(p,q) in enumerate(zip(s.points,pts)): p.co=(*q,1); p.radius=radii[i] if radii else 1
    if not poly: s.use_endpoint_u=True; s.order_u=4 if len(pts)>3 else 3
    return add(curvemesh(cu),m)
def lathe(prof,m,mx=Matrix(),n=40,uv=False):
    bm=bmesh.new(); rs=[[bm.verts.new((r*math.cos(2*pi*i/n),r*math.sin(2*pi*i/n),z)) for i in range(n)] for r,z in prof]
    for a,b in zip(rs,rs[1:]):
        for i in range(n): bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
    for e in(rs[0],rs[-1]): bm.faces.new(e)
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6); me=bm2(bm); me.transform(mx); return add(me,m)
cyl=lambda r,h,x,y,z,m,b=.003,n=32:lathe([(r-b,0),(r,b),(r,h-b),(r-b,h)],m,Matrix.Translation((x,y,z)),n)
def patch(r,a0,a1,z0,z1,x,y,m,n=16):
    me=bpy.data.meshes.new('p'); V=[];F=[];U=[]
    for i in range(n+1):
        a=a0+(a1-a0)*i/n; V+=[(x+r*math.cos(a),y+r*math.sin(a),z0),(x+r*math.cos(a),y+r*math.sin(a),z1)]
        if i<n: F.append((2*i,2*i+2,2*i+3,2*i+1)); U+=[(i/n,0),((i+1)/n,0),((i+1)/n,1),(i/n,1)]
    me.from_pydata(V,[],F); l=me.uv_layers.new(name='UV')
    for i,c in enumerate(U): l.data[i].uv=c
    return add(me,m)
F6=bpy.data.fonts.load(DC+'outfit600.ttf'); F8=bpy.data.fonts.load(DC+'outfit800.ttf')
def text(s,size,depth,m,mx,f=F6,align='CENTER'):
    cu=bpy.data.curves.new('x','FONT'); cu.body=s; cu.font=f; cu.size=size; cu.extrude=depth/2; cu.align_x=align; cu.align_y='CENTER'; me=curvemesh(cu); me.transform(mx@Matrix.Translation((0,0,depth/2))); return add(me,m,smooth=False)
PMX=json.load(open(DC+'pemex.json'))
def pemex(w,mx,depth=.008): return shape([[(a*w,b*w) for a,b in c] for c in PMX],depth,'letras',mx,0)

def nozzle(y,z,m):
    s=lambda x,k,dy=0:(x,y+dy,z+k)
    tube([s(.30,.135),s(.345,.125),s(.375,.09)],.0115,'acero',res=4)
    tube([s(.358,.118),s(.385,.09),s(.408,.03),s(.41,-.02)],.034,m,[.62,.95,1.05,.8])
    tube([s(.41,0),s(.408,-.06),s(.398,-.13),s(.392,-.17)],.021,m,[1.25,1,.95,1.05]); tube([s(.392,-.165),s(.388,-.2)],.0225,'plastico',poly=True)
    tube([s(.43,.03),s(.468,0),s(.47,-.06),s(.455,-.13),s(.4,-.168)],.0065,'plastico',res=3); tube([s(.42,.02),s(.443,-.03),s(.44,-.09),s(.43,-.12)],.0055,'acero',res=3)
    tube([s(.388,-.2),s(.386,-.255)],.0165,'acero',poly=True)
DIE=False  # módulo de diésel
def dispenser(nums):
    global M
    box(.62,1.10,.05,0,0,.025,'gris',.006); box(.54,1.0,.86,0,0,.47,'negro',.016,3)
    for s in(1,-1): box(.46,.10,2.1,0,s*.565,1.05,'alu',.04,5); box(.48,.115,.03,0,s*.565,.045,'negro',.005)
    head=[(-.5,.9),(.5,.9),(.5,1.56)]+[(.5-.07+.07*math.cos(t*pi/12),1.56+.07*math.sin(t*pi/12)) for t in range(1,7)]
    head+=[(-a,b) for a,b in reversed(head[2:])]
    shape([head],.58,'plastico',FX(-.29),.02,3)
    base=M.copy()
    for k in(0,1):
        M=base@Matrix.Rotation(k*pi,4,'Z')
        box(.014,.93,.73,.276,0,.47,'negro',.005); face(.905,.711,.2835,0,.47,'tapa')
        for a in(-.445,.445):
            for b in(.125,.815): cyl0(.283,a,b)
        w=.225; con=[(-w,.875),(w,.875),(w,1.6)]+[(w*math.cos(t*pi/24),1.6+.115*math.sin(t*pi/24)) for t in range(1,24)]+[(-w,1.6)]
        shape([con],.105,'plastico',FX(.255),.016,3)
        shape([rr(.32,.225,.02,cy=1.585),rr(.272,.180,.008,cy=1.585)[::-1]],.012,'negro',FX(.359),.003); face(.278,.186,.3605,0,1.585,'lcd')
        shape([rr(.32,.215,.02,cy=1.362),rr(.272,.186,.008,cy=1.362)[::-1]],.012,'negro',FX(.359),.003); face(.278,.194,.3605,0,1.362,'panel')
        box(.012,.15,.16,.364,-.075,1.172,'acero',.004)
        for i in range(12):
            c,r=i%3,i//3; yy=-.075+(c-1)*.04; zz=1.172+(1.5-r)*.036; box(.012,.031,.027,.374,yy,zz,'acero',.003); face(.027,.023,.3805,yy,zz,'teclado',(c/3+.03,1-(r+1)/4+.02,(c+1)/3-.03,1-r/4-.02))
        box(.03,.105,.16,.372,.085,1.172,'brillo',.01,3); box(.004,.07,.007,.3872,.085,1.142,'hueco',0); box(.004,.07,.004,.3872,.085,1.157,'led',0); text('Tarjeta',.022,.001,'letras',FX(.3872,.085,1.207))
        box(.012,.375,.216,.362,0,.982,'negro',.005); (face(.36,.2016,.3685,0,.982,'negro'),text('PEMEX',.035,.001,'letras',FX(.369,0,1.045)),text('Diesel',.085,.001,'letras',FX(.369,0,.97),F8)) if DIE else face(.36,.2016,.3685,0,.982,'productos')
        for a in(-.145,.145): lathe([(.0145,0),(.0145,.006),(.011,.008),(.010,.005)],'acero',Matrix.Translation((.368,a,1.045))@Matrix.Rotation(pi/2,4,'Y'),24)
        for s,m in((-1,'negro'),(1,'negro')) if DIE else((-1,'verdeplas'),(1,'rojoplas')):
            y=s*.36; shape([rr(.2,.40,.035,cy=1.21),rr(.15,.345,.025,cy=1.21)[::-1]],.055,'plastico',FX(.285,y),.007,3); face(.17,.37,.2925,y,1.21,'hueco'); box(.05,.12,.03,.31,y,1.05,'plastico',.006)
            nozzle(y,1.24,m)
            tube([(.386,y,.985),(.392,y,.86),(.43,y+s*.004,.60),(.43,y+s*.015,.36),(.41,y+s*.075,.25),(.375,y+s*.125,.42),(.345,y+s*.13,.95),(.325,y+s*.105,1.5),(.31,y+s*.085,1.93)],.0125,'hule',res=4,u=10)
            x,yy=.31,y+s*.085; cyl(.019,.05,x,yy,1.90,'hule'); cyl(.0165,.045,x,yy,1.95,'acero'); cyl(.024,.05,x,yy,1.995,'negro'); cyl(.0165,.06,x,yy,2.045,'acero')
            if nums[k][1]: text(nums[k][1+(s>0)],.05,.001,'letras',FX(.2905,y,1.45))
    M=base; copete(nums)
def cyl0(x,y,z): lathe([(.011,0),(.011,.003),(.007,.005)],'acero',Matrix.Translation((x,y,z))@Matrix.Rotation(pi/2,4,'Y'),16)
def copete(nums):
    A,B,R,z0,h=.85,1.44,.12,2.10,.38   # fondo (x), ancho (y), radio, base, alto
    shape([rr(A,B,R,10)],h-.02,'verde',Matrix.Translation((0,0,z0)),.006); shape([rr(A-.08,B-.08,R-.03,8)],.03,'negro',Matrix.Translation((0,0,z0-.02)),.004)
    shape([rr(A-.03,B-.03,R-.01,10),rr(A-.055,B-.055,R-.02,10)[::-1]],.012,'led',Matrix.Translation((0,0,z0-.013)))
    # sobrecubierta negra: rodea un extremo y termina en corte inclinado sobre ambas caras
    a,b,r=A/2+.014,B/2+.014,R+.014; q=r*pi/2; e=a-r
    def P(s):
        g=1 if s>=0 else -1; s=abs(s)
        if s<e: x,y=s,b
        elif s<e+q: t=(s-e)/r; x,y=e+r*math.sin(t),b-r+r*math.cos(t)
        else: x,y=a,b-r-(s-e-q)
        return g*x,y
    S0=e+q+.5; Lm=e+q+2*(b-r)
    def E(t): # avance del corte: curva abajo, recta a 61° arriba
        k=t*h; end=b-r+.02; c=.285 if True else 0
        return e+q+(b-r)+ (.48 - ( .285-(k-.05)/math.tan(math.radians(61)) if k>.05 else .285+ .16*(1-k/.05)**2))+.12
    nv=16; bm=bmesh.new(); rows=[]
    sm=[-S0+2*S0*i/90 for i in range(91)]
    for j in range(nv+1):
        t=(j/nv)**1.6; L=E(t); ex=[S0+(L-S0)*i/14 for i in range(1,15)]; row=[-v for v in reversed(ex)]+sm+ex
        rows.append([bm.verts.new((*P(s),z0-.012+t*(h+.012))) for s in row])
    for u,v in zip(rows,rows[1:]):
        for i in range(len(u)-1): bm.faces.new((u[i],u[i+1],v[i+1],v[i]))
    me=bm2(bm); 
    o=add(me,'negro'); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.012; so.offset=0; bv=o.modifiers.new('b','BEVEL'); bv.width=.002; bv.segments=1; bv.angle_limit=.9
    shape([rr(A+.03,B+.0,R+.01,10)],.008,'negro',Matrix.Translation((0,.0,z0+h-.012)))
    global M; base=M.copy()
    # cara 0 mira a +X: verde a la izquierda del observador (−Y)... en la cara opuesta queda a la derecha
    M=base; pemex(.68,FX(a+.004,-.17,z0+.13)); num(nums[0][0],FX(A/2,-.605,z0+.262))
    M=base@Matrix.Rotation(pi,4,'Z'); pemex(.68,FX(a+.004,-.53,z0+.13)); num(nums[1][0],FX(A/2,.605,z0+.262)); M=base
def num(s,mx): text(s,.17,.003,'negro',mx)

def isla():
    global M
    shape([rr(1.46,7.6,.3,10)],.2,'concreto',Matrix(),.012); shape([rr(1.475,7.615,.305,10)],.145,'amarillo',Matrix.Translation((0,0,.018)),.004)
    base=Matrix.Translation((0,0,.2))
    for y,n in((1.15,(('5','87','91'),('6','87','91'))),(-1.35,(('7','87','91'),('8','87','91')))): M=base@Matrix.Translation((0,y,0)); dispenser(n)
    for y in(2.7,-2.7):
        M=base@Matrix.Translation((0,y,0)); lathe([(.25,0),(.25,2.55)],'alu',n=72); lathe([(.25,2.565),(.25,5.1)],'alu',n=72); lathe([(.246,2.54),(.246,2.58)],'hueco',n=72); lathe([(.275,0),(.275,.035),(.253,.045)],'acero',n=72)
        for k in(0,1): patch(.2515,k*pi-.5,k*pi+.5,1.40,2.40,0,0,'senales')
        # extintor
        M=M@Matrix.Rotation(pi/2*(1 if y<0 else -1),4,'Z')@Matrix.Translation((.345,0,.62))
        lathe([(.0,0),(.07,0),(.08,.012),(.08,.40),(.074,.44),(.05,.475),(.028,.49),(.028,.51)],'rojo',n=48); patch(.0808,-1.0,1.0,.12,.36,0,0,'extintor'); cyl(.02,.035,0,0,.505,'acero'); box(.03,.028,.035,0,0,.555,'acero',.005)
        tube([(0,.01,.565),(0,-.06,.585),(0,-.13,.575)],.008,'negro'); tube([(0,.01,.575),(0,-.05,.62),(0,-.12,.635)],.008,'negro'); cyl(.018,.012,.02,0,.55,'blanco')
        tube([(0,.03,.55),(0,.10,.56),(.0,.135,.45),(.0,.12,.2),(0,.10,.1)],.0095,'hule'); tube([(0,.10,.11),(0,.097,.02)],.015,'negro',[.7,1.2],poly=True); box(.05,.10,.05,-.07,0,.42,'negro',.004); box(.02,.17,.02,0,0,.3,'negro',.003) if 0 else None
    # mueble de productos
    M=base@Matrix.Translation((0,-3.38,0)); H=1.75
    prof=[(-.27,0),(.27,0),(.27,H-.2)]+[(.27-.12+.12*math.cos(t*pi/16),H-.2+.12*math.sin(t*pi/16)) for t in range(1,7)]+[(-.27,H)]
    for y in(-.29,.29): shape([[(x,z) for x,z in prof]],.02,'negro',Matrix(((1,0,0,0),(0,0,-1,y+.01),(0,1,0,0),(0,0,0,1))),.003)
    cv=prof[2:]; shape([[(x*1.0+.001,z+.002) for x,z in cv]+[(x*1.045+.001,z+.016) for x,z in reversed(cv)]],.62,'verde',Matrix(((1,0,0,0),(0,0,-1,.31),(0,1,0,0),(0,0,0,1))),.002)
    tp=[(-.265,H-.52),(.265,H-.52)]+[(x*.98,z-.004) for x,z in prof[2:]]; shape([tp],.57,'negro',Matrix(((1,0,0,0),(0,0,-1,.285),(0,1,0,0),(0,0,0,1))),.003); box(.02,.56,1.3,0,0,.65,'negro',.002); box(.53,.57,.08,0,0,.04,'negro',.004); pemex(.36,FX(.2655,-.18,H-.38),.004); M2=M; M=M@Matrix.Rotation(pi,4,'Z'); pemex(.36,FX(.2655,-.18,H-.38),.004); M=M2
    for i in range(4):
        z=.08+i*.325
        if i: box(.53,.57,.012,0,0,z,'negro',.002)
        for s in(1,-1):
            tube([(s*.262,-.275,z+.07),(s*.262,.275,z+.07)],.004,'acero',poly=True,res=2)
            for j in range(5): bottle(s*.155,-.216+j*.108,z+.008,s)
    # agua y aire
    M=base@Matrix.Translation((0,3.42,0)); box(.26,.30,1.12,0,0,.56,'negro',.012,3); box(.32,.34,.10,.02,0,1.15,'negro',.02,3,Matrix.Rotation(-.25,4,'Y')); face(.27,.4745,.1312,0,.78,'agua'); box(.012,.3,.006,.13,0,.5,'led',0) 
    n=230; tube([(.17+.028*math.cos(i*.62)+ .02*math.sin(i/n*pi), .02+.028*math.sin(i*.62), .50-.46*(i/n)) for i in range(n)],.006,'verdeplas',poly=True,res=2); cyl(.018,.05,.155,.02,.5,'acero'); box(.06,.05,.05,.15,.02,.54,'plastico',.01)
    M=Matrix()
    for y in(4.18,-4.18):
        tube([(-.5,y,0),(-.5,y,.55),(-.5,y,.78),(-.5,y,.9),(-.38,y,.9),(-.1,y,.9),(.1,y,.9),(.38,y,.9),(.5,y,.9),(.5,y,.78),(.5,y,.55),(.5,y,0)],.045,'negro',res=8,u=12)
        for x in(-.5,.5):
            cyl(.09,.012,x,y,0,'acero')
            for z in(.36,.52): cyl(.0462,.085,x,y,z,'amarillo',.001)
def bottle(x,y,z,s):
    box(.075,.09,.17,x,y,z+.085,'azul',.016,3); lathe([(.026,.165),(.016,.19),(.016,.205)],'azul',Matrix.Translation((x,y,z)),14); cyl(.0175,.024,x,y,z+.203,'rojoplas',.002,14)
    quad(.07,.1,(x+s*.0382,y,z+.085),(0,s,0),(0,0,1),'aceite')

def techo():
    global G,M
    W,D,H=23,12.5,5.3; G='techo'
    # lámina acanalada
    n=int(W/.2); V=[];Fc=[]
    for i in range(n):
        x=-W/2+i*.2
        for dx,dz in((0,.025),(.006,0),(.182,0),(.188,.025)): V+=[(x+dx,-D/2,H+dz),(x+dx,D/2,H+dz)]
    for i in range(len(V)//2-1): Fc.append((2*i,2*i+1,2*i+3,2*i+2))
    me=bpy.data.meshes.new('t'); me.from_pydata(V,[],Fc); add(me,'techo',smooth=False)
    for x in(-9.4,-5.6,-1.9,1.9,5.6,9.4):
        for y in(-4,0,4): shape([rr(.62,.62,.03),rr(.54,.54,.02)[::-1]],.03,'blanco',Matrix.Translation((x,y,H-.022)),.003); quad(.55,.55,(x,y,H-.006),(-1,0,0),(0,1,0),'lampara')
    box(W+.7,D+.7,.06,0,0,H+.9,'blanco',0)
    for L,mx in((W,Matrix.Translation((0,-D/2,H))),(D,Matrix.Translation((W/2,0,H))@Matrix.Rotation(pi/2,4,'Z')),(W,Matrix.Translation((0,D/2,H))@Matrix.Rotation(pi,4,'Z')),(D,Matrix.Translation((-W/2,0,H))@Matrix.Rotation(-pi/2,4,'Z'))):
        M=mx; box(L+.1,.1,.2,0,0,-.0,'negro',.01); K=.47; k=round(L/3.3)
        for i in range(k):
            a,b=-L/2+i*L/k+.01,-L/2+(i+1)*L/k-.01; a2=a-(K-.3 if i==0 else 0); b2=b+(K-.3 if i==k-1 else 0)
            me=bpy.data.meshes.new('f'); me.from_pydata([(a,-.06,.08),(b,-.06,.08),(b2,-.53,.9),(a2,-.53,.9)],[],[(0,1,2,3)]); add(me,'verde',smooth=False)
        box(L+.4,.02,.02,0,-.06,.03,'led',0); M=Matrix()

def tienda():
    global G,M
    G='tienda'; Y=9.9; x0,x1=-8.1,4.9; h=3.1
    box(21,.2,4.3-h,1,Y+.1,h+(4.3-h)/2,'muro',0); box(x0+9.5,.2,h,(x0-9.5)/2,Y+.1,h/2,'muro',0); box(11.5-x1,.2,h,(11.5+x1)/2,Y+.1,h/2,'muro',0); box(x1-x0,.2,.15,(x0+x1)/2,Y+.1,.075,'gris',0)
    box(.2,6,4.3,-9.4,Y+3.1,2.15,'muro',0); box(.2,6,4.3,11.4,Y+3.1,2.15,'muro',0); box(21,.2,4.3,1,Y+6,2.15,'muro',0); box(21,6,.1,1,Y+3,4.2,'muro',0); box(.15,6,3.6,x1+.3,Y+3,1.8,'muro',0)
    quad(13.3,6,((x0+x1)/2,Y+3.1,.02),(1,0,0),(0,1,0),'pisotienda'); quad(13.4,6,((x0+x1)/2,Y+3.1,3.4),(-1,0,0),(0,1,0),'blanco')
    for x in(-6.5,-3.9,-1.3,1.3,3.7):
        for y in(1.6,4.2): quad(1.2,.3,(x,Y+y,3.39),(-1,0,0),(0,1,0),'luztienda')
    box(21.6,.45,.62,1,Y-.15,4.4,'negro',.01); box(21.6,.02,.03,1,Y-.385,4.12,'led',0); box(13.6,1.1,.12,-1.6,Y-.5,3.35,'blanco',.01)
    text('TIENDA',.62,.05,'letras',Matrix(((1,0,0,-5),(0,0,-1,Y-.385),(0,1,0,4.38),(0,0,0,1))),F8)
    for i in range(9): box(.06,.1,h-.15,x0+(x1-x0)*i/8,Y+.05,.15+(h-.15)/2,'negro',.004)
    for z in(.18,2.35,h-.03): box(x1-x0,.09,.06,(x0+x1)/2,Y+.05,z,'negro',.004)
    for x in(7.2,9.2): box(1.0,.06,2.2,x,Y-.02,1.12,'gris',.01); box(.03,.05,.16,x+.38,Y-.07,1.1,'acero',.006)
    def shelf(x,y,w,lv,s):
        box(w,.04,lv*.36+.1,x,y,(lv*.36+.1)/2,'blanco',0)
        for i in range(lv):
            box(w,.36,.025,x,y-s*.18,.1+i*.36,'blanco',0); a=x-w/2+.05
            while a<x+w/2-.14:
                c=random.randrange(16); pw=random.uniform(.07,.13); ph=random.uniform(.14,.28)
                for r in range(random.randint(2,5)):
                    if a>x+w/2-.14: break
                    o=box(pw-.01,.2,ph,a+pw/2,y-s*.22,.115+i*.36+ph/2,'paleta',0)
                    for q in o.data.uv_layers[0].data: q.uv=((c+.5)/16,.5)
                    a+=pw
    for x in(-6.4,-3.2,0,3.0): shelf(x,Y+2.3,2.3,4,1)
    shelf(-1.6,Y+5.8,12.6,7,1)

def vidrio(): 
    global G
    Y=9.9; x0,x1=-8.1,4.9; h=3.1; G='vidrio'; mat('vidrio',c='#0a0f0d',r=.03).diffuse_color=(0,0,0,.2); quad(x1-x0,h-.2,((x0+x1)/2,Y+.05,h/2+.1),(1,0,0),(0,0,1),'vidrio')
def piso():
    global G
    G='piso'; quad(46,34,(-1,0,0),(1,0,0),(0,1,0),'piso',(0,0,46/2.4,34/2.4))

OB={}
def juntar():
    bpy.ops.object.select_all(action='DESELECT')
    for g,l in GR.items():
        dg=bpy.context.evaluated_depsgraph_get()
        for o in l:
            if o.modifiers: me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me; me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
            o.select_set(True)
        bpy.context.view_layer.objects.active=l[0]; bpy.ops.object.join(); o=bpy.context.view_layer.objects.active; o.name=g; OB[g]=o
        # normales: planos limpios con biseles suaves
        if g in('isla',):
            bpy.ops.object.shade_smooth_by_angle(angle=math.radians(50)); w=o.modifiers.new('w','WEIGHTED_NORMAL'); w.keep_sharp=True; bpy.ops.object.modifier_apply(modifier='w')
        o.select_set(False); print(g,len(o.data.polygons),'caras',len(o.data.materials),'materiales')
def copias():
    for i,x in enumerate((-7.4,7.4)): o=bpy.data.objects.new(f'isla{i+2}',OB['isla'].data); o.location.x=x; sc.collection.objects.link(o)
def luz():  # cielo HDRI + sol
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; t=w.node_tree; bg=t.nodes['Background']; e=t.nodes.new('ShaderNodeTexEnvironment'); e.image=img(S+'hd/wide_street_01.hdr'); tc=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); ROT=math.radians(-35); mp.inputs['Rotation'].default_value[2]=-ROT
    t.links.new(tc.outputs['Generated'],mp.inputs[0]); t.links.new(mp.outputs[0],e.inputs[0]); cl=t.nodes.new('ShaderNodeVectorMath'); cl.operation='MINIMUM'; cl.inputs[1].default_value=(6,6,6); t.links.new(e.outputs[0],cl.inputs[0]); t.links.new(cl.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=1.0
    l=bpy.data.lights.new('sol','SUN'); l.energy=5.5; l.angle=math.radians(.7); l.color=(1,.93,.82); so=bpy.data.objects.new('sol',l); sc.collection.objects.link(so); az,el=math.radians(-62),math.radians(40); so.rotation_euler=Vector((math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el))).to_track_quat('Z','Y').to_euler()
    sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.use_adaptive_sampling=True; cy.max_bounces=6; cy.sample_clamp_indirect=6; cy.caustics_reflective=cy.caustics_refractive=False
if os.path.basename(sys.argv[0])=='modelo.py':
    isla(); techo(); tienda(); piso(); vidrio(); juntar(); copias(); luz(); bpy.ops.wm.save_as_mainfile(filepath=S+'est.blend')
