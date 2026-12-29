// node contornos.js <salida>: contornos del águila (rojo y blanco) como polígonos
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),L=JSON.parse(fs.readFileSync(path.join(__dirname,'../../js/pemex.json')));
(async()=>{const b=await chromium.launch(),p=await b.newPage();await p.setContent('<svg xmlns="http://www.w3.org/2000/svg"><path id="p"/></svg>');const o={};
for(const k of ['white','red'])o[k]=await p.evaluate(d=>{const el=document.getElementById('p'),res=[];let cur=[],last=null;const st=.12;el.setAttribute('d',d);const N=el.getTotalLength();
 for(let s=0;s<=N;s+=st){const a=el.getPointAtLength(s);if(last&&Math.hypot(a.x-last.x,a.y-last.y)>st*3){res.push(cur);cur=[]}cur.push([+a.x.toFixed(3),+a.y.toFixed(3)]);last=a}res.push(cur);return res.filter(c=>c.length>4)},L[k]);
fs.writeFileSync(process.argv[2]+'/aguila.json',JSON.stringify(o));await b.close();for(const k in o){const P=o[k].flat();console.log(k,o[k].length,Math.min(...P.map(q=>q[0])),Math.max(...P.map(q=>q[0])),Math.min(...P.map(q=>q[1])),Math.max(...P.map(q=>q[1])))}})();
