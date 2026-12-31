# Interior de las oficinas según las dos plantas del plano. Lo ejecuta plaza.py (grupo «oficina»; los cristales van en «lunas»). Muebles y acabados son propuesta.
# Deja en <TRABAJO>/plz-muros.json los muros y muebles que detienen al visitante, en coordenadas web, para js/oficinas-muros.js
mat('madera',tex=DC+'madera.jpg',r=.45); mat('duela',tex=DC+'duela.jpg',r=.4); mat('ofi',tex=DC+'ofi.jpg',r=.5); mat('pantof',tex=DC+'ofi.jpg',r=.25,em='#ffffff',es=.6); mat('luzof',c='#ffffff',em='#fffaf3',es=17); mat('tela',c='#666d73',r=.9); mat('murof',c='#efeeeb',r=.85); mat('inox',c='#b4b7b9',r=.4); mat('mueble',c='#dfe1e1',r=.45)
add2=add
def add(me,m,uv=None,smooth=True):
    o=add2(me,m,uv,smooth)
    if m in('madera','duela'):
        u=o.data.uv_layers[0].data
        for l in u: l.uv=l.uv/1.2
    return o
B0,T0,B1,T1=.15,3.0,3.95,6.75; MUR=[[],[]]
ATL=dict(estacion=(0,.666,.5,1),pipa=(.5,.666,1,1),noche=(0,.333,.5,.666),hoja=(.5,.51,.75,.666),datos=(.75,.51,1,.666),rutas=(.5,.333,.75,.51),tanques=(.75,.333,1,.51))
def tope(n,x0,y0,x1,y1,r=0): MUR[n].append([round(v,2) for v in(x0,-y0,x1,-y1,r)])
def pared(p,q,hue=(),n=0,z=None,m='murof',t=.12,cara=False,libre=()): # hue: (u,z,ancho,alto); los que llegan al piso dejan pasar, salvo puertas cerradas (libre=False)
    z0,z1=z or((B0,T0),(B1,T1))[n]; F,L=marco(p,q); g=rbx(0,z0,L,z1)
    for h in hue: g=g.difference(rbx(h[0],h[1],h[0]+h[2],h[1]+h[3]))
    solid(g,.02 if cara else t,m,F@at(0,0,0 if cara else -t/2),0); a=0
    if cara: # la cara pegada al muro no se ve
        me=GR[G][-1].data; bm=bmesh.new(); bm.from_mesh(me); w=F.to_3x3()@Vector((0,0,1)); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.normal.dot(w)<-.9],context='FACES'); bm.to_mesh(me); bm.free()
    for h in sorted(h for h in hue if h[1]<=z0+.01 and len(h)==4)+[(L,)]:
        if h[0]-a>.03: s,e=F@Vector((a,0,0)),F@Vector((h[0],0,0)); tope(n,s.x,s.y,e.x,e.y,-.10 if not cara else -.14)
        if len(h)>1: a=h[0]+h[2]
    return F
def puertai(F,u,z,w=.9,h=2.15,ab=0,bis=0,tx=None,t=.12): # marco y hoja; ab: 0 cerrada, ±1 abierta hacia ese lado; bis: 1 = bisagra a la derecha
    shape([[(u-.05,z),(u,z),(u,z+h),(u+w,z+h),(u+w,z),(u+w+.05,z),(u+w+.05,z+h+.05),(u-.05,z+h+.05)]],t+.03,'grafito',F@at(0,0,-t/2-.015))
    if ab: K=F@at(u+(w if bis else 0),z,ab*(t/2+.01))@Matrix.Rotation(-ab*pi/2*(-1 if bis else 1),4,'Y')@at(-w if bis else 0,0,0)
    else: K=F@at(u,z,0)
    shape([[(.01,.01),(w-.01,.01),(w-.01,h-.01),(.01,h-.01)]],.04,'madera',K@at(0,0,-.02)); c=.07 if bis else w-.19
    for s in(.02,-.05): shape([rr(.12,.02,.009,3,c+.06,1.0)],.03,'acero',K@at(0,0,s))
    if tx: shape([rr(.12+.046*len(tx),.13,.01,2,u+w/2,z+1.62)],.008,'grafito',F@at(0,0,.021 if not ab else t/2)); text(tx,.055,.004,'letras',F@at(u+w/2,z+1.62,.03 if not ab else t/2+.008))
def en(x,y,a=0,n=0): global M; M=at(x,y,(B0,B1)[n])@Matrix.Rotation(a,4,'Z')
def fuera(): global M; M=Matrix()
def pan(k,w,h,o,r,m='ofi',u=(0,0,1)): quad(w,h,o,r,u,m,ATL[k])
def silla(op=True): # mira hacia −y
    if op:
        box(.50,.48,.08,0,0,.47,'tela',.03,2); box(.46,.06,.56,0,.25,.82,'tela',.025,2); box(.05,.05,.24,0,.27,.52,'negro',0); cyl(.025,.33,0,0,.1,'acero',.002,10)
        for i in range(5): shape([[(0,-.02),(.3,-.013),(.3,.013),(0,.02)]],.03,'negro',Matrix.Rotation(i*1.2566,4,'Z')@at(0,0,.07)); 
        for i in range(5): box(.05,.05,.07,.28*math.cos(i*1.2566),.28*math.sin(i*1.2566),.035,'negro',0)
        for s in(-1,1): box(.05,.26,.03,s*.28,.02,.68,'negro',.01,1); box(.03,.03,.2,s*.28,.06,.57,'negro',0)
    else:
        box(.48,.46,.06,0,0,.46,'tela',.025,2); box(.46,.045,.40,0,.235,.80,'tela',.02,2)
        for s in(-1,1): tube([(s*.23,.25,.95),(s*.23,.22,.46),(s*.23,-.21,.44),(s*.23,-.23,.012),(s*.23,.24,.012)],.012,'acero',res=1,poly=True)
def monitor(x,y,k='hoja',w=.56): box(w+.02,.025,w*.625+.02,x,y,1.17,'negro',.005,1); pan(k,w,w*.6,(x,y+.0135,1.17),(-1,0,0),'pantof'); box(.05,.03,.2,x,y-.02,.9,'negro',0); box(.24,.16,.012,x,y,.757,'negro',0)
def escritorio(w=1.6,d=.75,k=('hoja',),ele=0,caj=1): # quien trabaja se sienta del lado +y
    box(w,d,.035,0,0,.7325,'madera',.004,1)
    for s in(-1,1): box(.035,d-.06,.71,s*(w/2-.04),0,.357,'grafito',0)
    box(w-.12,.02,.42,0,-d/2+.1,.5,'mueble',0)
    if ele: box(.5,1.0,.035,ele*(w/2-.25),d/2+.5,.7325,'madera',.004,1); box(.46,.03,.71,ele*(w/2-.25),d/2+.96,.357,'grafito',0)
    if caj: x=-w/2+.27 if ele<=0 else w/2-.27; x=(-1 if ele>=0 else 1)*(w/2-.27); box(.38,.5,.56,x,.06,.29,'mueble',.004,1); [box(.12,.012,.012,x,.315,z,'acero',0) for z in(.16,.33,.5)]
    for i,q in enumerate(k): monitor((i-(len(k)-1)/2)*.62,-.12,q)
    box(.42,.14,.02,0,.16,.76,'negro',.004,1); box(.06,.1,.025,.32,.17,.762,'negro',.01,1); box(.21,.29,.012,-w/2+.35,.02,.756,'blanco',0); cyl(.04,.095,w/2-.3,-.1,.75,'blanco',.003,14)
def planta(s=1): lathe([(.13*s,0),(.17*s,.42*s),(.15*s,.42*s),(.14*s,.36*s)],'grafito',Matrix(),20); hojas(.36*s,.85*s)
def hojas(z,s): # hojas rectas que casi no salen de la maceta
    V=[];Q=[]
    for i in range(17):
        a=i*2.39996; q=i/17; e=math.radians(74+13*q); L=s*random.uniform(.7,1.05); r=.03+.07*(1-q); k=len(V)
        for j in range(6):
            v=j/5; w=.034*(1-v**3)+.002; R=r+L*v*math.cos(e); h=z+L*v*math.sin(e); b=a+.5*v
            for c in(-1,1): V.append((R*math.cos(a)-c*w*math.sin(b),R*math.sin(a)+c*w*math.cos(b),h))
            if j: n=k+2*j; Q.append((n-2,n-1,n+1,n))
    me=bpy.data.meshes.new('h'); me.from_pydata(V,[],Q); add(me,'agave')
def cuadro(F,u,z,k,w=1.2): h=w*.667; shape([[(u-w/2-.03,z-h/2-.03),(u+w/2+.03,z-h/2-.03),(u+w/2+.03,z+h/2+.03),(u-w/2-.03,z+h/2+.03)]],.03,'grafito',F); c=F@Vector((u,z,.0315)); quad(w,h,tuple(c),tuple(F.to_3x3()@Vector((1,0,0))),(0,0,1),'ofi',ATL[k])
def librero(w=1.8,h=2.0,niv=5): # al muro por +y, abierto hacia −y
    box(w,.03,h,0,.15,h/2,'mueble',0)
    for s in(-1,1): box(.03,.33,h,s*(w/2-.015),0,h/2,'mueble',0)
    for i in range(niv+1):
        z=.05+i*(h-.07)/niv; box(w-.06,.33,.025,0,0,z,'mueble',0)
        if i<niv and i!=2:
            a=random.uniform(0,.5); q=(w-.06)*random.uniform(.55,.95); quad(q,.29,(-(w-.06-q)/2,-.09,z+.16),(1,0,0),(0,0,1),'ofi',(a,.003,a+q/3.6,.333)); box(q,.2,.28,-(w-.06-q)/2,.015,z+.155,'tela',0)
        elif i==2: box(.26,.2,.03,-w/4,0,z+.03,'tela',0); box(.24,.18,.03,-w/4,0,z+.06,'blanco',0); cyl(.06,.2,w/4,0,z+.013,'grafito',.004,14)
def credenza(w=1.6): box(w,.42,.62,0,0,.35,'madera',.004,1); box(w-.08,.38,.04,0,0,.02,'negro',0); [box(.006,.004,.56,-w/2+(i+1)*w/3,-.212,.35,'negro',0) for i in range(2)]
def interior_oficinas():
    global G,M; G='oficina'; random.seed(7)
    hueco=rbx(-6.3,6.4,-3.12,8.56)
    # pisos y plafones (solo donde se puede ver)
    pb=unary_union([rbx(-3.08,2.5,4.6,7.0),rbx(-6.5,6.45,-1.85,10.25),rbx(-1.86,7,.3,10.75),rbx(-6.5,10.2,-3.35,12.93)]); pa=unary_union([rbx(-.55,2.5,4.6,7.0),rbx(-3.08,5.24,-.5,10.05),rbx(-.6,6.9,.8,9.0),rbx(-.55,8.97,4.6,12.93),rbx(-6.3,6.4,-3,10.9),rbx(-11.67,8.74,-4,12.93),rbx(-5.5,10,-.55,13.86)])
    flat(pb.union(rbx(-.12,2.0,2.12,2.6)),.16,'pisotienda'); flat(unary_union([rbx(-7+i*.8,2,-6.995+i*.8,13) for i in range(15)]+[rbx(-7,2.1+i*.8,5,2.105+i*.8) for i in range(14)]).intersection(pb),.1612,'junta'); flat(pa.difference(hueco),B1,'duela')
    for g,z in((pb.difference(hueco),T0),(pa,T1)):
        flat(g,z,'blanco'); GR['oficina'][-1].data.flip_normals()
    L0=[(1,3.9),(3.4,3.9),(-1.7,3.9),(-1.7,6.1),(1,6.1),(3.4,6.1),(-2.45,8.6),(-4.6,9.4),(-.8,9.2),(-5.7,11.6),(-4.2,11.6)]; L1=[(1.2,3.9),(1.2,5.7),(3.4,3.9),(3.4,5.7),(-1.8,6.4),(-1.8,8.9),(.1,8),(1.2,10.2),(1.2,11.8),(3.4,10.2),(3.4,11.8),(-4.2,11.2),(-4.2,12.8),(-2,11.2),(-2,12.8),(-4.7,9.3),(-5.2,7.5),(-7,9.8),(-7,11.8),(-9,9.8),(-9,11.8),(-10.9,9.8),(-10.9,11.8)]
    for l,z in((L0,T0),(L1,T1)):
        for x,y in l: quad(1.2,.3,(x,y,z-.004),(-1,0,0),(0,1,0),'luzof')
    # --- forros interiores de los muros de fachada, con sus ventanas
    pared((4.59,2.54),(-.25,2.54),[(.61,1.6,1.0,1.4),(2.47,.15,2.24,2.62)],cara=True); pared((-.25,2.53),(-3.07,2.53),[(1.42,1.42,.62,1.0)],cara=True); pared((4.59,7.06),(4.59,2.54),[(2.38,1.0,1.4,1.4),(.38,2.0,.8,.6)],cara=True)
    pared((-3.07,2.53),(-3.07,6.48),cara=True); pared((-6.5,12.92),(-3.35,12.92),[(.54,1.0,2.2,1.4)],cara=True)
    for p,q,c in(((-3.07,6.48),(-6.25,6.48),True),((-6.25,6.48),(-6.25,8.5),True),((-6.25,8.56),(-3.06,8.56),False)): pared(p,q,z=(B0,T1),cara=c); MUR[1].append(MUR[0][-1])
    pared((4.59,2.54),(-.49,2.54),[(1.06,5.47,2.11,1.07)],1,cara=True); pared((4.59,12.92),(4.59,2.54),[(7.14,5.0,2.4,1.5),(.64,5.0,2.4,1.5)],1,cara=True); pared((-11.65,12.92),(4.59,12.92),[(12.59,5.0,2.6,1.5),(6.15,B1,4.95,2.8,'j'),(.39,5.0,3.9,1.5)],1,cara=True)
    tope(1,-11.65,12.92,-5.5,12.92,-.14); tope(1,-.55,12.92,4.59,12.92,-.14)
    pared((-3.07,5.24),(-3.07,6.48),(),1,cara=True); pared((-6.2,8.75),(-11.65,8.75),(),1,cara=True); box(.06,.24,2.8,-6.22,8.65,5.35,'murof',0)
    F=pared((-11.65,8.75),(-11.65,12.92),[(1.5,B1,.9,2.15,'c')],1,cara=True); puertai(F,1.5,B1,tx='ARCHIVO',t=.03)
    # sala de juntas volada
    pared((-5.42,12.9),(-5.42,13.86),(),1,cara=True); pared((-.6,13.86),(-.6,12.9),(),1,cara=True); pared((-5.44,13.85),(-.58,13.85),[(.94,4.91,3.2,1.68)],1,cara=True)
    # --- planta baja
    pared((-.29,2.53),(-.29,5.27),[(1.75,1.05,.8,.95)]); F=marco((-.29,2.53),(-.29,5.27))[0]; box(.3,.9,.03,-.29,4.68,1.045,'madera',0); luna(F,1.75,1.05,.8,.95)
    pared((2.2,5.27),(2.2,2.53)); F=marco((2.2,5.21),(2.2,2.55))[0]; caja(F,.0,2.66,B0,T0,.06,.075,'pizarra'); cuadro(F@at(0,0,.075),1.0,1.75,'estacion',1.15)
    F=pared((4.59,5.27),(-.29,5.27),[(1.4,B0,.9,2.15),(3.05,B0,1.05,2.4)]); puertai(F,1.4,B0,ab=-1,tx=None); shape([[(3.0,B0),(3.05,B0),(3.05,2.55),(4.1,2.55),(4.1,B0),(4.15,B0),(4.15,2.6),(3.0,2.6)]],.15,'grafito',F@at(0,0,-.075)); rotulito(F,1.85,2.47,'CONTROL DE GAS')
    F=pared((.3,7.0),(4.59,7.0),[(1.35,B0,.8,2.15,'c'),(2.6,B0,.8,2.15,'c')]); puertai(F,1.35,B0,.8,tx='HOMBRES'); puertai(F,2.6,B0,.8,tx='MUJERES')
    pared((.3,10.75),(.3,7.0)); pared((-1.85,7.0),(-1.85,10.75),[(2.0,B0,1.0,2.4)]); pared((-1.85,7.65),(.3,7.65)); pared((.3,10.75),(-1.85,10.75))
    F=pared((-6.5,10.25),(-1.85,10.25),[(2.1,B0,.9,2.15),(3.6,B0,.8,2.15,'c')]); puertai(F,2.1,B0,ab=-1,bis=1); puertai(F,3.6,B0,.8,tx='ASEO'); rotulito(F,1.7,1.75,'TRÁFICO')
    F=pared((-6.5,8.5),(-6.5,12.92),[(.45,B0,.9,2.15,'c')]); puertai(F,.45,B0,tx='COCHERA'); pared((-3.35,10.25),(-3.35,12.92))
    # escalera: 18 peraltes en dos tramos con descanso
    p=(B1-B0)/18; hu=.26; F,_=marco((-5.2,6.5),(-3.12,6.5)); fl=.95; d=B0+9*p
    a=[(0,B0),(2.08,B0)]; b=[(0,B0),(2.08,B0)]; c=[]
    for i in range(1,9): a+=[(2.08-hu*(i-1),B0+i*p-.03),(2.08-hu*i,B0+i*p-.03)]; c+=[(hu*(i-1),d+i*p-.03),(hu*i,d+i*p-.03)]
    b+=c[::-1]; shape([a],fl,'blanco',F@at(0,0,-fl)); shape([b],fl,'blanco',F@at(0,0,-fl-1.05)); box(1.05,2.02,.2,-5.725,7.51,d-.13,'blanco',0); box(1.08,2.02,.03,-5.71,7.51,d-.015,'madera',0)
    for i in range(1,9): box(hu+.02,fl,.03,-3.12-hu*(i-.5)+.01,6.5+fl/2,B0+i*p-.015,'madera',0); box(hu+.02,fl,.03,-5.2+hu*(i-.5)-.01,7.55+fl/2,d+i*p-.015,'madera',0)
    box(.06,2.08,B1-T0,-3.10,7.52,(B1+T0)/2-.005,'blanco',0)
    for A,Bb in(((-3.05,7.47,B0+.95),(-5.25,7.47,d+.95)),((-5.25,7.53,d+.95),(-3.05,7.53,B1+.95))):
        tube([A,Bb],.022,'madera',res=2,poly=True)
        for i in range(5): t=.04+i*.23; x,y,z=(A[k]+(Bb[k]-A[k])*t for k in range(3)); h=.93-(.1 if i else 0); box(.02,.02,h,x,y,z-h/2,'grafito',0)
    box(.05,1.0,.04,-3.10,7.0,B1+1.0,'madera',0); [box(.03,.03,1.0,-3.10,y,B1+.5,'grafito',0) for y in(6.52,7.0,7.5)]; F,_=marco((-3.10,6.5),(-3.10,7.5)); luna(F,.04,B1+.08,.92,.86)
    tope(0,-3.12,7.5,-5.2,7.5,-.30); tope(1,-3.12,7.5,-5.2,7.5,-.30); tope(0,-3.12,7.55,-3.12,8.5,-.1); tope(1,-3.10,6.5,-3.10,7.45,-.14)
    # muebles de planta baja
    for y in(4.05,4.7): en(1.82,y,-pi/2); silla(False)
    tope(0,1.85,4.0,1.85,4.75,-.05); fuera(); box(1.3,.8,.012,1.0,3.35,.166,'negro',0)
    en(-1.75,4.95,0); box(2.1,.55,1.02,0,0,.51,'mueble',.004,1); box(2.16,.62,.04,0,0,1.04,'madera',.004,1); box(2.1,.01,.12,0,.28,.92,'grafito',0); box(1.7,.55,.03,0,-.5,.74,'madera',0); box(.05,.45,.73,-.8,-.5,.36,'grafito',0); box(.05,.45,.73,.8,-.5,.36,'grafito',0)
    en(-1.75,4.42,pi); monitor(0,-.1,'hoja'); box(.42,.14,.02,0,.12,.765,'negro',.004,1); en(-1.75,3.75,pi); silla(); tope(0,-2.75,4.95,-.75,4.95,.1)
    en(-2.45,2.78,pi); credenza(1.0); tope(0,-2.9,2.78,-1.9,2.78); fuera(); F,_=marco((-.4,2.55),(-3.0,2.55)); text('FACTURACIÓN',.2,.025,'grafito',F@at(1.3,2.68,.0),F8)
    en(3.95,3.7,pi/2); escritorio(1.6,.7,('tanques','datos')); en(3.2,3.7,pi/2); silla(); tope(0,3.95,2.95,3.95,4.45,.05); fuera(); box(.7,.42,1.9,2.62,2.8,1.1,'mueble',.006,1); box(.006,.006,1.84,2.62,3.012,1.1,'negro',0); [box(.02,.03,.16,2.62+s*.05,3.02,1.15,'acero',0) for s in(-1,1)]; tope(0,2.62,2.8,2.62,3.0)
    en(-.15,7.32,pi); box(.32,.32,1.0,0,0,.5,'blanco',.02,1); lathe([(.05,1.0),(.13,1.08),(.135,1.36),(.1,1.4)],'azul',Matrix(),20); box(.1,.02,.05,0,-.17,.85,'negro',0); tope(0,-.15,7.3,-.14,7.3,-.1); en(-1.4,7.33); planta(1.1); tope(0,-1.4,7.3,-1.39,7.3,-.15); fuera()
    en(4.2,6.45); planta(1.2); tope(0,4.2,6.45,4.21,6.45); fuera()
    # café
    box(2.0,.6,.86,-.78,10.38,.58,'mueble',.004,1); box(2.03,.64,.04,-.78,10.37,1.03,'piedra',0); box(2.0,.34,.7,-.78,10.52,2.05,'madera',.004,1); [box(.006,.004,.66,-1.28+i*.5,10.348,2.05,'negro',0) for i in range(3)]; [box(.006,.004,.8,-1.28+i*.5,10.078,.58,'negro',0) for i in range(3)]
    box(.5,.36,.012,-.2,10.36,1.05,'inox',0); tube([(-.2,10.56,1.05),(-.2,10.56,1.35),(-.2,10.38,1.36),(-.2,10.38,1.28)],.012,'acero',res=2,poly=True); box(.28,.36,.4,-1.45,10.42,1.25,'negro',.02,2); box(.2,.01,.1,-1.45,10.235,1.35,'acero',0); box(.48,.34,.28,-.85,10.44,1.19,'inox',.01,1); box(.3,.01,.2,-.9,10.266,1.19,'negro',0); [cyl(.038,.09,-1.2+.0*i,10.2+i*.1,1.05,'blanco',.003,12) for i in range(3)]
    box(.6,.62,1.7,-.06,8.02,1.0,'inox',.02,2); box(.6,.008,.01,-.06,8.334,1.35,'negro',0); box(.02,.03,.4,-.3,8.35,1.1,'negro',0); tope(0,-.06,8.0,-.06,8.1,.1); cyl(.4,.03,-.75,9.05,.87,'madera',.004,32); cyl(.035,.7,-.75,9.05,.17,'grafito',.002,12); cyl(.24,.02,-.75,9.05,.16,'grafito',.004,24); en(-.75,9.62,0); silla(False); en(-.75,8.48,pi); silla(False); fuera(); tope(0,-.75,8.6,-.75,9.5,.05); tope(0,-1.78,10.38,.24,10.38,.1)
    # encargado de tráfico
    en(-5.0,11.75,0); escritorio(1.9,.8,('hoja','datos')); en(-5.0,12.45,0); silla()
    for x in(-5.4,-4.6): en(x,10.98,pi); silla(False)
    fuera(); tope(0,-5.9,11.75,-4.1,11.75,.1); tope(0,-5.5,11.0,-4.65,11.0,0); F,_=marco((-6.43,10.4),(-6.43,12.8)); pizarron(F,1.25,1.65,'rutas'); F,_=marco((-3.42,12.8),(-3.42,10.4)); cuadro(F,1.1,1.7,'pipa',1.2)
    # --- planta alta
    F=pared((-.55,5.24),(-3.07,5.24),[(.35,B1,.85,2.15,'c')],1); puertai(F,.35,B1,.85,tx='ARCHIVO')
    pared((-.55,2.53),(-.55,7.06),(),1); F=pared((-.55,7.0),(4.59,7.0),[(.2,B1,.9,2.15)],1); puertai(F,.2,B1,ab=1); F=pared((4.59,8.97),(-.55,8.97),[(4.04,B1,.9,2.15)],1); puertai(F,4.04,B1,ab=1,bis=1)
    F=pared((.8,7.0),(.8,8.97),[(.55,B1,.85,2.15,'c')],1); F=marco((.8,8.97),(.8,7.0))[0]; puertai(F,.57,B1,.85,tx='COMUNICACIÓN')
    pared((-.55,8.91),(-.55,13.0),(),1)
    F=pared((-4.75,10.0),(-.55,10.0),[(3.15,B1,.9,2.15),(.12,B1+.1,2.85,2.3)],1); puertai(F,3.15,B1,ab=-1,bis=1); tope(1,-4.75,10,-1.6,10,-.1); ventana(F,.12,B1+.1,2.85,2.3,3,'luna',.035,(),.04,.03); rotulito(F,2.28,B1+1.5,'SALA DE JUNTAS',.5)
    pared((-5.5,10.75),(-4.75,10.0),(),1); pared((-5.5,12.95),(-5.5,10.75),(),1); F=pared((-4.1,8.6),(-4.1,10.0),[(.22,B1,.95,2.3)],1); shape([[(.17,B1),(.22,B1),(.22,B1+2.3),(1.17,B1+2.3),(1.17,B1),(1.22,B1),(1.22,B1+2.35),(.17,B1+2.35)]],.15,'grafito',F@at(0,0,-.075))
    en(-2.72,5.85,pi/2,1); box(1.0,.45,.1,0,0,.42,'tela',.03,2); box(.9,.4,.04,0,0,.35,'madera',0); [box(.03,.4,.34,s*.4,0,.17,'grafito',0) for s in(-1,1)]; tope(1,-2.72,5.5,-2.72,6.2,-.1); fuera(); F,_=marco((-3.05,5.3),(-3.05,6.45)); cuadro(F,.58,B1+1.6,'noche',.85)
    en(-2.75,9.62,0,1); planta(1.15); tope(1,-2.75,9.6,-2.74,9.6,-.1); fuera()
    # privados
    for y,ele,k,ly,la,cy in((4.5,1,'noche',6.76,0,2.6),(11.2,-1,'estacion',9.21,pi,0)):
        en(2.7,y,-pi/2,1); escritorio(1.9,.85,('hoja',),ele); en(3.5,y,-pi/2,1); silla()
        for q in(-.42,.42): en(1.85,y+q,pi/2,1); silla(False)
        en(2.9,ly,la,1); librero(2.0,2.05); tope(1,1.9,ly,3.9,ly,.0); tope(1,2.7,y-.9,2.7,y+.9,.15); tope(1,1.85,y-.4,1.85,y+.4,.0); fuera()
        F,_=marco((-.48,y-1.6),(-.48,y+1.4)); cuadro(F,1.5,B1+1.6,k,1.35)
        en(4.2,(3.0,12.5)[ele<0],0,1); planta(1.15); en(-.1,y-.1 if ele>0 else y+.3,pi/2,1); credenza(1.7); tope(1,-.15,y-.9,-.15,y+(.7 if ele>0 else 1.1),-.05); fuera()
    # sala de juntas: ocho lugares y pantalla
    en(-3.1,12.0,0,1); shape([rr(2.5,1.1,.12,6)],.04,'madera',at(0,0,.71),.004,1); [box(.5,.6,.7,s*.75,0,.355,'grafito',.01,1) for s in(-1,1)]; box(.3,.2,.05,0,0,.775,'negro',.02,1)
    for x in(-.8,0,.8):
        for s in(-1,1): en(-3.1+x,12.0+s*.86,0 if s>0 else pi,1); silla()
    en(-1.45,12.0,-pi/2,1); silla(); fuera(); tope(1,-4.3,12,-1.7,12,.5)
    F,_=marco((-5.43,10.9),(-5.43,13.7)); caja(F,.5,2.0,B1+1.15,B1+2.02,0,.05,'negro',.005); c=F@Vector((1.25,B1+1.585,.0515)); pan('datos',1.45,.81,tuple(c),(0,1,0),'pantof')
    en(-5.18,12.15,pi/2,1); credenza(1.7); tope(1,-5.2,11.3,-5.2,13,-.05); fuera(); F,_=marco((-.62,13.6),(-.62,10.2)); pizarron(F,1.3,B1+1.6,'rutas')
    # contabilidad: cinco lugares
    for x in(-10.55,-8.75,-6.95): en(x,12.4,pi,1); escritorio(1.55,.7,('hoja',),1 if x<-7 else 0); en(x-.05,11.7,pi,1); silla(); tope(1,x-.75,12.4,x+.75,12.4,.05); tope(1,x,11.75,x+.01,11.75,-.1)
    for x in(-10.0,-7.9): en(x,9.2,0,1); escritorio(1.55,.7,('datos',),-1); en(x+.05,9.9,0,1); silla(); tope(1,x-.75,9.2,x+.75,9.2,.05); tope(1,x,9.9,x+.01,9.9,-.1)
    fuera(); F,_=marco((-6.4,8.77),(-11.5,8.77)); cuadro(F,1.5,B1+1.75,'pipa',1.0); cuadro(F,3.65,B1+1.75,'estacion',1.0)
    en(-6.05,11.6,-pi/2,1); M=M@at(0,.32,0); librero(1.7,1.6,4); tope(1,-5.75,10.9,-5.75,12.4,.0); fuera()
    json.dump(MUR,open(S+'plz-muros.json','w'))
def rotulito(F,u,z,t,w=None): w=w or .13+.052*len(t); shape([rr(w,.14,.01,2,u,z)],.008,'grafito',F@at(0,0,.06)); text(t,.058,.004,'letras',F@at(u,z,.068))
def pizarron(F,u,z,k,w=1.6): h=w*.7; shape([[(u-w/2-.03,z-h/2-.03),(u+w/2+.03,z-h/2-.03),(u+w/2+.03,z+h/2+.03),(u-w/2-.03,z+h/2+.03)]],.02,'alu',F); c=F@Vector((u,z,.0215)); quad(w,h,tuple(c),tuple(F.to_3x3()@Vector((1,0,0))),(0,0,1),'ofi',ATL[k])
def luna(F,u,z,w,h):
    global G; g=G; G='lunas'; caja(F,u,u+w,z,z+h,-.006,.006,'vidrio'); G=g
