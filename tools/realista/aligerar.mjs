// node aligerar.mjs entrada.glb salida.glb: simplifica la isla y el diésel sin que se note de cerca (el error es relativo al tamaño del grupo). Ejecutar con @gltf-transform instalado; GT = carpeta con node_modules
import {createRequire} from 'module'; import {pathToFileURL} from 'url';
const rq=createRequire(process.env.GT+'/x.js'),im=m=>import(pathToFileURL(rq.resolve(m)));
const {NodeIO}=await im('@gltf-transform/core'),{ALL_EXTENSIONS}=await im('@gltf-transform/extensions'),{weldPrimitive,simplifyPrimitive}=await im('@gltf-transform/functions'),{MeshoptSimplifier}=await im('meshoptimizer');
await MeshoptSimplifier.ready; const io=new NodeIO().registerExtensions(ALL_EXTENSIONS),d=await io.read(process.argv[2]); let a=0,b=0;
for(const m of d.getRoot().listMeshes()){if(!/^(isla|diesel)/.test(m.getName())&&!m.listParents().some(n=>/^(isla|diesel)/.test(n.getName?.()||'')))continue;
 const di=/^diesel/.test(m.getName())||m.listParents().some(n=>/^diesel/.test(n.getName?.()||''));
 for(const p of m.listPrimitives()){const n=p.getIndices().getCount()/3;a+=n;if(n<700||(di&&p.getMaterial().getName()==='letras')){b+=n;continue}weldPrimitive(p);simplifyPrimitive(p,{simplifier:MeshoptSimplifier,ratio:/amarillo/.test(p.getMaterial().getName())?.25:.12,error:(di?.0007:.0025)*(/letras|amarillo/.test(p.getMaterial().getName())?.25:1),lockBorder:false});b+=p.getIndices()?p.getIndices().getCount()/3:0;if(p.getIndices()&&!p.getIndices().getCount())p.dispose()}}
// texturas chicas, salvo las tabletas del tótem
const sharp=rq('sharp');for(const x of d.getRoot().listTextures()){const u=x.getName()+x.getURI(),g=/tabletas|rotulos/.test(u);x.setImage(await sharp(Buffer.from(x.getImage())).resize({width:/rotulos/.test(u)?2048:g?1440:/empaques|refri|ofi\b|ofi\./.test(u)?1024:512,withoutEnlargement:true}).webp({quality:g?88:80}).toBuffer()).setMimeType('image/webp')}
(await im('@gltf-transform/extensions')).EXTTextureWebP&&d.createExtension((await im('@gltf-transform/extensions')).EXTTextureWebP).setRequired(true);
// camión: donde no hay textura quedan solo las coordenadas de luz (el visor las toma del canal 0)
for(const m of d.getRoot().listMeshes())if(/^(tractor|remolque)/.test(m.getName()))for(const p of m.listPrimitives())if(!p.getMaterial().getBaseColorTexture()){p.setAttribute('TEXCOORD_0',p.getAttribute('TEXCOORD_1'));p.setAttribute('TEXCOORD_1',null)}
console.log('isla',a,'→',b,'triángulos');await io.write(process.argv[3],d);
