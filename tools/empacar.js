// node tools/empacar.js → dist/signumex.html, todo el sitio en un solo archivo
const fs=require('fs'),es=require('esbuild');
const uri=(f,m)=>`data:${m};base64,`+fs.readFileSync(f).toString('base64');
const js=es.buildSync({entryPoints:['js/site.js'],bundle:true,format:'esm',minify:true,write:false,target:'safari16',alias:{three:'./vendor/three.module.js'},supported:{'top-level-await':true}}).outputFiles[0].text.replace(/<\/script/g,'<\\/script');
const pack={};for(const f of fs.readdirSync('img'))pack[f]=uri('img/'+f,'image/jpeg');
const tot=uri('tex/totem.jpg','image/jpeg');
let st={...pack};
// el tótem existe como textura y como foto: la textura se renombra
const code=js.replace(/\.\.\/tex\/totem\.jpg/g,'../tex/textura-totem.jpg');
st['textura-totem.jpg']=tot;st['senales.png']=uri('tex/senales.png','image/png');st['logistics.png']=uri('tex/logistics.png','image/png');
for(const l of['mexico','logistics'])st[l+'.svg']=uri(`logo/${l}.svg`,'image/svg+xml');
for(const j of['letras','pemex'])st[j+'.json']=JSON.parse(fs.readFileSync(`js/${j}.json`));
let css=fs.readFileSync('css/site.css','utf8').replace('../fonts/outfit.woff2',uri('fonts/outfit.woff2','font/woff2')).replace(' url(../img/general-dia.jpg) center/cover','');
let h=fs.readFileSync('index.html','utf8').replace(/(\.(?:css|js))\?v=[0-9a-f]+/g,'$1');const sub=(a,b)=>{if(!h.includes(a))throw a;h=h.replace(a,()=>b)};
sub('<link rel="stylesheet" href="css/site.css">',`<style>${css}</style>`);
h=h.replace(/<link rel="preload"[^>]*>\n/,'').replace(/<script type="importmap">.*?<\/script>\n/,'');
h=h.replace(/<img([^>]*?) src="(?:img|logo)\/([^"]+)"/g,(m,c,f)=>`<img${c} data-f="${f}"`);
sub('<script type="module" src="js/site.js"></script>',`<script>globalThis.PACK=${JSON.stringify(st).replace(/</g,'\\u003c')};document.querySelectorAll('[data-f]').forEach(i=>i.src=PACK[i.dataset.f]);document.getElementById('stage').style.background='#cfeafa url('+PACK['general-dia.jpg']+') center/cover'</script>\n<script type="module">${code}</script>`);
fs.mkdirSync('dist',{recursive:true});fs.writeFileSync('dist/signumex.html',h);console.log((h.length/1e6).toFixed(2)+' MB');
