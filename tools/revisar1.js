// node tools/revisar1.js ANCHOxALTO carpeta [dark]
const {chromium}=require('playwright');const [W,H]=process.argv[2].split('x').map(Number),O=process.argv[3],dark=process.argv[4];
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const c=await b.newContext({viewport:{width:W,height:H},hasTouch:W<900,isMobile:W<900,reducedMotion:'reduce',colorScheme:dark?'dark':'light'});const p=await c.newPage(),T=O+'/n'+W,log=[];let ext=0;
p.on('request',r=>/^https?:/.test(r.url())&&ext++);p.on('pageerror',e=>log.push('ERR '+e.message));p.on('console',m=>m.type()==='error'&&log.push(m.text().slice(0,200)));
await p.goto('file:///home/user/signumex/dist/signumex.html');await p.waitForSelector('.stage.on',{timeout:45000});await p.waitForTimeout(1200);await p.screenshot({path:T+'-1.png'});
const cur=()=>p.evaluate(()=>[...document.querySelectorAll('#deck button')].findIndex(x=>x.getAttribute('aria-current')==='true')+' '+estacion.state.stop);
if(W<961){await p.evaluate(()=>{const d=document.getElementById('deck'),c=d.children[6];d.scrollLeft=c.offsetLeft-20});await p.waitForTimeout(900)}else await p.click('#deck button[data-i="6"]');
log.push('pipa: '+await cur());await p.waitForTimeout(1200);await p.screenshot({path:T+'-2.png'});
await p.click('#b-time');log.push('noche '+await p.textContent('#b-time'));await p.click('#b-look');log.push('antes '+await p.textContent('#b-look'));await p.click('#b-look');await p.click('#b-time');
await p.click('#comb button[data-go="faldon"]');await p.waitForTimeout(900);log.push('pieza: '+await cur()+' y='+await p.evaluate(()=>scrollY));
await p.click('[data-ask="s-log"]');log.push('radio: '+await p.evaluate(()=>document.querySelector(':checked').id));
await p.click('#form [type=submit]');log.push(await p.textContent('#f-out'));await p.fill('#f-name','Prueba');await p.fill('#f-tel','5500000000');await p.click('#form [type=submit]');log.push(await p.textContent('#f-out'));
await p.click('#p-next');await p.waitForTimeout(300);log.push('galería: '+await p.evaluate(()=>document.getElementById('rail').scrollLeft));
await p.evaluate(async()=>{for(const i of document.images){i.loading='eager';await i.decode().catch(()=>{})}});
log.push('externas '+ext+' rotas '+await p.evaluate(()=>[...document.images].filter(i=>!i.naturalWidth).length)+' desborde '+await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth));
await p.evaluate(()=>scrollTo(0,0));await p.addStyleTag({content:'.top{position:absolute!important}'});await p.screenshot({path:T+'-full.png',fullPage:true});console.log(W,log.join(' | '));await b.close()})();
