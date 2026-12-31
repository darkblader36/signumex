# limpia el ruido de los mapas de luz (OIDN) y los guarda como WebP; reduce cielo, reflejos y texturas
import numpy as np,subprocess,sys,os
from PIL import Image,ImageFilter
S=__import__('os').environ['TRABAJO']+'/'; W=__import__('os').path.abspath(__file__+'/../../../3d')+'/'; os.makedirs(W,exist_ok=True); RANGE=12
import pyoidn; B=os.path.dirname(pyoidn.__file__)+'/oidn'; env=dict(os.environ,LD_LIBRARY_PATH=B+'/lib')
def pfm(p,a): open(p,'wb').write(b'PF\n%d %d\n-1.0\n'%(a.shape[1],a.shape[0])+a[::-1].astype('<f4').tobytes())
def rd(p):
    f=open(p,'rb'); f.readline(); w,h=map(int,f.readline().split()); f.readline(); return np.frombuffer(f.read(),'<f4').reshape(h,w,3)[::-1]
def den(a,k):
    pfm(S+k+'.pfm',a); os.chmod(B+'/bin/oidnDenoise',0o755); r=subprocess.run([B+'/bin/oidnDenoise','-f','RTLightmap','--hdr',S+k+'.pfm','-o',S+k+'o.pfm'],env=env,capture_output=True,text=True)
    if r.returncode: print(r.stdout[-300:],r.stderr[-300:])
    return np.maximum(rd(S+k+'o.pfm'),0)
if 'log-sombra' in sys.argv: # sombra del camión sobre la avenida: qué fracción de luz quita
    sys.argv.remove('log-sombra'); a,b=(den(np.load(f'{S}lm_log-{k}.npy').copy(),k).mean(2) for k in('sombra','sombra0')); s=np.clip(1-a/np.maximum(b,1e-3),0,1); s[s<.02]=0
    Image.fromarray((s*255+.5).astype('uint8')).resize((1024,480),1).convert('RGB').save(W+'sombra-camion.webp',quality=90); print('sombra',s.max())
def rodadas(n): # rodadas y manchas del asfalto
    yy,xx=np.mgrid[0:n,0:n]; X=(xx+.5)/n*160-76; Z=(yy+.5)/n*160-78; m=np.ones((n,n))
    nz=lambda s,k:np.asarray(Image.fromarray((np.random.default_rng(k).random((s,s))*255).astype('uint8')).resize((n,n),3).filter(ImageFilter.GaussianBlur(3)),float)/255
    m=.74+.22*nz(14,1)+.16*nz(90,2)+.14*nz(300,3); f=(Z>23.4)&(Z<35.6); l=(X>29.4)&(X<38.4)&~f
    for c in(26.7,32.3):
        for q in(-.85,.85): m*=1-.16*f*np.exp(-((Z-c-q)/.32)**2)
    for c in(31.6,36.2):
        for q in(-.85,.85): m*=1-.16*l*np.exp(-((X-c-q)/.32)**2)
    return m
for f in sys.argv[1:]:
    g=f.removeprefix('n-'); RANGE=3 if g!=f or g=='plz-oficina' else 12  # de noche hay menos luz: más precisión en lo oscuro
    a=np.load(f'{S}lm_{f}.npy').copy(); a=den(a,f)
    if g=='plz-oficina': # cierra las líneas oscuras donde un muro topa con otro (hasta 4 puntos)
        for op in(np.maximum,np.minimum):
            for ax in(0,1): b=a.copy(); [op(b,np.roll(a,k,ax),out=b) for k in(-2,-1,1,2)]; a=b
    if g!=f and g in('ext-calle','ext-jardin','log-sombra','plz-calle','plz-jardin'): a=.3*a+.7*(a.mean(2)+.012)[...,None]*np.array([1.06,1,.84])  # el cielo azul teñía el pasto y las banquetas
    if g=='ext-calle': a=a*rodadas(a.shape[0])[...,None]
    if g=='plz-calle': # rodadas de la avenida
        n=a.shape[0]; yy=(np.mgrid[0:n,0:n][0]+.5)/n*180-90; m=np.ones((n,n))
        for c in(37.1,43.2):
            for q in(-.85,.85): m*=1-.15*np.exp(-((yy-c-q)/.35)**2)
        a=a*m[...,None]
    if g=='plz-patio': # juntas del concreto, desgaste y rodadas de los carriles a 45°
        import json; from PIL import ImageDraw
        n=a.shape[0]; yy,xx=np.mgrid[0:n,0:n]; X=(xx+.5)/n*60-30; Y=32.5-(yy+.5)/n*65; rng=np.random.default_rng(3)
        nz=lambda s,k:np.asarray(Image.fromarray((np.random.default_rng(k).random((s,s))*255).astype('uint8')).resize((n,n),3).filter(ImageFilter.GaussianBlur(3)),float)/255
        co=Image.new('L',(n,n)); d=ImageDraw.Draw(co)
        for p in json.load(open(S+'plz-conc.json')): d.polygon([((x+30)/60*n,(32.5-y)/65*n) for x,y in p],fill=255)
        co=np.asarray(co)/255; m=.84+.14*nz(12,1)+.10*nz(60,2)+.09*nz(240,4)
        U=((X-1.2)+(Y+20.4))/2**.5; V=(-(X-1.2)+(Y+20.4))/2**.5; j=np.ones((n,n)); w=.02
        for t in(U,V): e=np.abs((t+1.8)%3.6-1.8); j*=1-.3*np.exp(-(e/w)**2)-.05*np.exp(-(e/.12)**2)
        tone=np.random.default_rng(5).random((60,60)); j*=.955+.08*tone[((U+80+1.8)//3.6).astype(int)%60,((V+80+1.8)//3.6).astype(int)%60]
        m*=1+(j-1)*co; largo=1/(1+(np.abs(V)/13)**6)
        for c in(-6.6,-1.7,1.7,6.6):
            for q in(-.78,.78): m*=1-.15*np.exp(-((U-c-q+.1*np.sin(V*.3))/.2)**2)*largo*(.6+.8*nz(60,7))
            for i in range(20): cx,cz,r=c+rng.normal(0,.45),rng.uniform(-4,4),rng.uniform(.06,.2); m*=1-rng.uniform(.08,.28)*np.exp(-(((U-cx)**2+(V-cz)**2)/r**2)**1.5)
        a=a*m[...,None]
    if g=='log-sombra': # tramo de avenida bajo el camión, de noche: x −20 a 27, z 23.45 a 35.55
        a=np.asarray(np.stack([np.asarray(Image.fromarray(a[...,q]).resize((1536,400),1)) for q in range(3)],2)); m=Image.fromarray(rodadas(2048).astype('f4')); k=2048/160; a=a*np.asarray(m.transform((1536,400),0,(47/1536*k,0,56*k,0,12.1/400*k,101.45*k),2))[...,None]
    if g in('piso','ext-patio'):
        # juntas, desgaste, huellas y pintura: varían el color del concreto
        n=a.shape[0]; rng=np.random.default_rng(3); yy,xx=np.mgrid[0:n,0:n]; X0,PR=(-24,34) if g=='piso' else (-19,38); X=(xx+.5)/n*46+X0; Z=(yy+.5)/n*PR-17  # coordenadas web
        def nz(s,seed):
            r=np.random.default_rng(seed).random((s,s)); return np.asarray(Image.fromarray((r*255).astype('uint8')).resize((n,n),3).filter(ImageFilter.GaussianBlur(4)),float)/255
        m=.80+.16*nz(9,1)+.12*nz(40,2)+.10*nz(160,4)
        for v,o in((X,1.85),(Z,1.75)): d=np.abs((v+o)%3.7-1.85) if v is X else np.abs((v+o)%3.5-1.75); m*=1-.62*np.exp(-(d/.012)**2)-.10*np.exp(-(d/.10)**2)
        tone=np.random.default_rng(5).random((40,40)); m*=.95+.09*tone[((Z+30)//3.5).astype(int)%40,((X+35)//3.7).astype(int)%40]
        for c in(3.7,-3.7,11.1,-11.1):   # rodadas en cada carril
            for q in(-.78,.78): m*=1-.13*np.exp(-((X-c-q+.12*np.sin(Z*.35))/.2)**2)*(.6+.8*nz(60,7))
            oil=np.zeros_like(m)
            for i in range(26):
                cx,cz,r=c+rng.normal(0,.5),rng.uniform(-6,7),rng.uniform(.03,.22); oil+=rng.uniform(.1,.4)*np.exp(-(((X-cx)**2+((Z-cz)*rng.uniform(.7,1.3))**2)/r**2)**1.5)
            m*=1-np.clip(oil,0,.5)
        a=a*m[...,None]; line=np.zeros_like(m)
        for c in(-3.7,3.7,-11.1,11.1):
            u,w=np.abs(X-c),Z-9.2; line=np.maximum(line,((u<.14)&(w>-1)&(w<.35))|((w>=.35)&(w<1.15)&(u<(1.15-w)*.55)))
        if g!='piso': line*=0  # en el exterior la pintura es parte del modelo
        line=line*(.55+.45*(nz(220,9)>.42)); a=a*(1+line[...,None]*(np.array([1.25,.80,.10])-1))
    e=np.sqrt(np.clip(a/RANGE,0,1)); e=e+(np.random.default_rng(1).random(e.shape)-.5)/255; Image.fromarray((np.clip(e,0,1)*255+.5).astype('uint8')).save(f'{W}luz-{f}.webp',quality=100 if g in('ext-techo','ext-totem','plz-techo','plz-totem') else 98 if g=='plz-oficina' else 95,method=5); print(f,os.path.getsize(f'{W}luz-{f}.webp')//1024,'KB',a.max())
