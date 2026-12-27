// node tools/capturas.js  → genera las imágenes provisionales en img/
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const root=path.join(__dirname,'..'),mt={'.html':'text/html','.js':'text/javascript','.json':'application/json','.css':'text/css','.woff2':'font/woff2','.jpg':'image/jpeg','.png':'image/png'};
const srv=http.createServer((q,r)=>{const f=path.join(root,decodeURI(q.url.split('?')[0]));fs.readFile(f,(e,b)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':mt[path.extname(f)]||'application/octet-stream'});r.end(b)})}).listen(0);
const A=process.argv.slice(2);const all=[['general-noche','general',1,true],['general-dia','general',0,true],['antes','general',0,false],['totem','totem',1,true],['faldon','faldon',0,true],['dispensario','dispensario',0,true],['senales','senales',0,true],['estructura','estructura',0,true],['autotanque','autotanque',0,true]];const shots=all.filter(s=>!A.length||A.includes(s[0]));
(async()=>{const port=srv.address().port,b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const p=await b.newPage({viewport:{width:1280,height:720}});p.on('console',m=>console.log(m.text().slice(0,300)));p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto(`http://localhost:${port}/tools/capturas.html`);await p.waitForFunction(()=>window.S||window.ERR,null,{timeout:60000});const er=await p.evaluate(()=>window.ERR);if(er){console.log(er);process.exit(1)}
for(const [n,s,g,a] of shots){const d=await p.evaluate(([s,g,a])=>{for(let i=0;i<2;i++)S.snap(s,g,a);return document.querySelector('canvas').toDataURL('image/jpeg',.86)},[s,g,a]);fs.writeFileSync(path.join(root,'img',n+'.jpg'),Buffer.from(d.split(',')[1],'base64'))}
await b.close();srv.close()})();
