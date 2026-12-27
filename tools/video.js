// node tools/video.js <parte> <carpeta>: captura cuadros; los quietos se guardan una vez con su duración
const {chromium}=require('playwright'),fs=require('fs');const part=+process.argv[2],dir=process.argv[3]+'/v'+part;fs.mkdirSync(dir,{recursive:true});
const F=24,go=i=>['go',i],tests=[[[0],['wait',2.4],go(1),['wait',2.6]],[[1],go(2),['wait',2.6],go(3),['wait',2.4]],[[3],go(4),['wait',2.4],go(5),['wait',2.6]],[[5],go(6),['wait',2.2],go(0),['wait',1]],[[0],['time'],['wait',2.4],['time'],['look'],['wait',1.6],['look'],['wait',2.6]]];
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const p=await b.newPage({viewport:{width:405,height:720},deviceScaleFactor:16/9});await p.goto('file:///home/user/signumex/dist/signumex.html');await p.waitForSelector('.stage.on',{timeout:45000});
await p.addStyleTag({content:'*{transition:none!important;scroll-behavior:auto!important}'});await p.evaluate(()=>{const f=Element.prototype.scrollTo;Element.prototype.scrollTo=function(o){f.call(this,{...o,behavior:'instant'})}});await p.waitForTimeout(300);
let n=0,list='';const shot=async d=>{const f=`${dir}/${String(n++).padStart(4,'0')}.jpg`;await p.screenshot({path:f,type:'jpeg',quality:90,clip:{x:0,y:0,width:405,height:720}});list+=`file '${f}'\nduration ${d}\n`};
const adv=async()=>p.evaluate(dt=>estacion.step(dt),1/F);
const S=tests[part];await p.evaluate(()=>estacion.hold());if(S[0][0])await p.evaluate(s=>document.querySelector(s).click(),`#deck button[data-i="${S[0][0]}"]`);for(let i=0;i<8;i++)await p.evaluate(()=>estacion.step(1));for(let i=0;i<60;i++)if(!await adv())break;
for(const [k,v] of S.slice(1)){if(k==='wait'){await shot(v);continue}
 if(k==='go')await p.evaluate(s=>document.querySelector(s).click(),`#deck button[data-i="${v}"]`);else await p.evaluate(s=>document.querySelector(s).click(),'#b-'+k);
 for(let i=0;i<70;i++){if(!await adv())break;await shot((1/F).toFixed(5))}}
fs.writeFileSync(dir+'/list.txt',list);console.log(part,n);await b.close()})();
