// node tools/realista/graficas.js <salida>: dibuja las gráficas del dispensario y saca los contornos vectoriales para Blender
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),R=path.join(__dirname,'../..'),O=process.argv[2];
const b64=(f,m)=>`data:${m};base64,`+fs.readFileSync(path.join(R,f)).toString('base64');
(async()=>{const b=await chromium.launch(),p=await b.newPage();p.on('pageerror',e=>console.log(e.message));
await p.setContent(`<style>@font-face{font-family:Outfit;src:url(${b64('fonts/outfit.woff2','font/woff2')});font-weight:100 900}</style><b style="font-family:Outfit">.</b>`);
const out=await p.evaluate(async([L,SG])=>{await Promise.all([500,600,700,800].map(w=>document.fonts.load(w+' 40px Outfit')));
const G='#009d51',K='#141414',RD='#e12627',o={};
const im=await new Promise(r=>{const i=new Image;i.onload=()=>r(i);i.src=SG});
const word=new Path2D(L.word),wh=new Path2D(L.white),rd=new Path2D(L.red);
const W=(x,px,py,w,c='#fff')=>{x.save();x.translate(px,py);x.scale(w/142.2,w/142.2);x.translate(-367.98,-234.78);x.fillStyle=c;x.fill(word);x.restore()};
const E=(x,px,py,h)=>{x.save();x.translate(px,py);x.scale(h/99.8,h/99.8);x.translate(-157.06,-192.87);x.fillStyle='#fff';x.fill(wh);x.fillStyle=RD;x.fill(rd);x.restore()};
const T=(x,s,px,py,z,c,a='left',w=700)=>{x.font=w+' '+z+'px Outfit';x.fillStyle=c;x.textAlign=a;x.textBaseline='middle';x.fillText(s,px,py)};
const mk=(n,w,h,f,q)=>{const c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d');f(x,w,h);o[n]=q?c.toDataURL('image/jpeg',.92):c.toDataURL()};
const seg=(x,s,px,py,h,c)=>{const m={0:'abcdef',1:'bc',2:'abged',3:'abgcd',4:'fgbc',5:'afgcd',6:'afgedc',7:'abc',8:'abcdefg',9:'abcdfg'},w=h*.5,t=h*.11;const q={a:[t,0,w-2*t,t],g:[t,h/2-t/2,w-2*t,t],d:[t,h-t,w-2*t,t],f:[0,t*.7,t,h/2-t],b:[w-t,t*.7,t,h/2-t],e:[0,h/2+t*.3,t,h/2-t],c:[w-t,h/2+t*.3,t,h/2-t]};
 x.save();x.translate(px,py);x.transform(1,0,-.08,1,0,0);let k=0;for(const ch of s){if(ch==='.'){x.fillStyle=c;x.fillRect(k-t*1.2,h-t,t,t);continue}for(const g in q){x.fillStyle=m[ch].includes(g)?c:'rgba(20,30,20,.06)';x.fillRect(k+q[g][0],...q[g].slice(1))}k+=w*1.35}x.restore()};
mk('lcd',800,520,(x,w,h)=>{const g=x.createLinearGradient(0,0,w,h);g.addColorStop(0,'#c9d6c4');g.addColorStop(1,'#aebda9');x.fillStyle=g;x.fillRect(0,0,w,h);
 T(x,'VENTA  $',40,70,46,'#1c261e');seg(x,'485.60',330,36,130,'#141c16');T(x,'LITROS',40,250,46,'#1c261e');seg(x,'20.450',330,206,130,'#141c16');T(x,'PRECIO POR LITRO  $',40,430,40,'#1c261e');seg(x,'23.74',540,390,84,'#141c16')},1);
mk('panel',800,560,(x,w,h)=>{x.fillStyle='#f1f2f2';x.fillRect(0,0,w,h);x.fillStyle=G;x.fillRect(0,0,w,110);W(x,40,30,290);T(x,'Bienvenido',760,58,50,'#fff','right',600);
 ['Apague el motor','Levante la pistola','Verifique que marque ceros','Conserve su comprobante'].forEach((s,i)=>{x.fillStyle=G;x.beginPath();x.arc(74,176+i*100,32,0,7);x.fill();T(x,i+1+'',74,178+i*100,40,'#fff','center');T(x,s,134,178+i*100,46,'#26292b','left',500)})},1);
mk('productos',1000,560,(x,w,h)=>{[['Magna','87',G,0],['Premium','91',RD,500]].forEach(([s,n,c,k])=>{x.fillStyle=c;x.fillRect(k,0,500,h);W(x,k+42,226,150);T(x,s,k+38,310,96,'#fff','left',700);x.fillStyle='#111';x.beginPath();x.roundRect(k+330,404,136,120,14);x.fill();T(x,n,k+398,468,92,'#fff','center');T(x,'octanos',k+40,486,44,'#fff','left',500)});
 x.fillStyle=K;x.beginPath();x.moveTo(300,0);x.lineTo(700,0);x.lineTo(660,104);x.lineTo(340,104);x.fill();T(x,'Oprima para elegir',500,48,38,'#fff','center',500)},1);
mk('tapa',1400,1100,(x,w,h)=>{x.fillStyle='#121212';x.fillRect(0,0,w,h);E(x,150,-150,1290)},1);
mk('teclado',600,600,(x,w,h)=>{x.fillStyle='#b9bdc1';x.fillRect(0,0,w,h);[...'123456789*0#'].forEach((s,i)=>T(x,s,100+(i%3)*200,75+Math.floor(i/3)*150,84,'#1b1d1f','center',700))},1);
mk('extintor',600,760,(x,w,h)=>{x.fillStyle='#f3f3f1';x.fillRect(0,0,w,h);x.fillStyle=RD;x.fillRect(0,0,w,170);T(x,'EXTINTOR',w/2,70,96,'#fff','center',800);T(x,'Polvo químico seco',w/2,136,42,'#fff','center',500);['A','B','C'].forEach((s,i)=>{x.fillStyle=['#1f8a4c','#d3322a','#2459a8'][i];x.fillRect(50+i*175,210,150,150);T(x,s,125+i*175,290,120,'#fff','center')});['1. Quite el seguro','2. Apunte a la base','3. Presione la palanca','4. Mueva de lado a lado'].forEach((s,i)=>T(x,s,50,430+i*80,48,'#222','left',500))},1);
mk('senales',512,2048,(x,w,h)=>{[0,1,2,3].forEach(i=>{x.drawImage(im,i*256,0,256,256,0,i*512,512,512)})},1);
mk('agua',512,900,(x,w,h)=>{x.fillStyle=K;x.fillRect(0,0,w,h);x.strokeStyle='#fff';x.lineWidth=16;x.lineJoin='round';x.beginPath();x.moveTo(256,170);x.bezierCurveTo(330,280,350,330,350,370);x.arc(256,370,94,0,Math.PI);x.bezierCurveTo(162,330,182,280,256,170);x.stroke();T(x,'Agua y aire',256,540,76,'#fff','center',600);W(x,136,680,240)},1);
mk('aceite',512,700,(x,w,h)=>{x.fillStyle='#1b3f9e';x.fillRect(0,0,w,h);x.fillStyle='#fff';x.fillRect(0,170,w,300);T(x,'ACEITE',256,270,120,'#1b3f9e','center',800);T(x,'15W-40',256,380,90,'#e12627','center',700);T(x,'946 ml',256,580,64,'#fff','center',500)},1);
mk('paleta',256,16,(x)=>{['#c8452c','#2b57c9','#e2b13c','#3c8b62','#f3efe4','#6a4b86','#e8792b','#20242b','#d9d9d6','#7fb5d6','#b3202a','#4a7d2e','#efd75a','#8b5a33','#dd6f9b','#0f6f7a'].forEach((c,i)=>{x.fillStyle=c;x.fillRect(i*16,0,16,16)})});
return o},[JSON.parse(fs.readFileSync(R+'/js/pemex.json')),b64('tex/senales.png','image/png')]);
for(const k in out){const [h,d]=out[k].split(',');fs.writeFileSync(`${O}/${k}.${h.includes('jpeg')?'jpg':'png'}`,Buffer.from(d,'base64'))}
await b.close();
// contorno de la palabra PEMEX como polígonos: muestrea el trazo SVG en el navegador
const c=await chromium.launch(),q=await c.newPage();await q.setContent('<svg xmlns="http://www.w3.org/2000/svg"><path id="p"/></svg>');
const poly=await q.evaluate(L=>{const res=[];const el=document.getElementById('p');el.setAttribute('d',L.word);const N=el.getTotalLength();
 // separa subtrazos por saltos
 let cur=[],last=null;const st=.12;for(let s=0;s<=N;s+=st){const a=el.getPointAtLength(s);if(last&&Math.hypot(a.x-last.x,a.y-last.y)>st*3){res.push(cur);cur=[]}cur.push([a.x,a.y]);last=a}res.push(cur);return res},JSON.parse(fs.readFileSync(R+'/js/pemex.json')));
// simplifica (Douglas-Peucker)
const dp=(P,e)=>{if(P.length<3)return P;let m=0,k=0;const[a,z]=[P[0],P[P.length-1]],l=Math.hypot(z[0]-a[0],z[1]-a[1]);for(let i=1;i<P.length-1;i++){const d=l<1e-6?Math.hypot(P[i][0]-a[0],P[i][1]-a[1]):Math.abs((z[0]-a[0])*(a[1]-P[i][1])-(a[0]-P[i][0])*(z[1]-a[1]))/l;if(d>m){m=d;k=i}}return m>e?[...dp(P.slice(0,k+1),e).slice(0,-1),...dp(P.slice(k),e)]:[a,z]};
fs.writeFileSync(O+'/pemex.json',JSON.stringify(poly.map(P=>dp(P,.06).map(([x,y])=>[(x-367.98)/142.2,-(y-234.78-25.14)/142.2]))));console.log(poly.length,'contornos');await c.close()})();
