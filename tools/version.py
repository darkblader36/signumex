# Pone ?v=<huella> a los css y js propios para que el navegador no use copias viejas. Correr antes de publicar: python3 tools/version.py
import re,hashlib,glob
P=[*sorted(glob.glob('*.html')),*sorted(glob.glob('js/*.js'))]; limpio=lambda t:re.sub(r'(\.(?:css|js))\?v=[0-9a-f]+',r'\1',t)
T={p:limpio(open(p).read()) for p in P}
v=hashlib.sha1(''.join([T[p] for p in P]+[open(p).read() for p in sorted(glob.glob('css/*.css'))]).encode()).hexdigest()[:8]
for p,t in T.items():
    t=re.sub(r'((?:href|src)="(?:css|js)/[\w-]+\.(?:css|js))"',rf'\1?v={v}"',t) if p.endswith('.html') else re.sub(r"((?:from |import\()'\./[\w-]+\.js)'",rf"\1?v={v}'",t)
    open(p,'w').write(t)
print(v)
