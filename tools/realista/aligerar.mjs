// node aligerar.mjs entrada.glb salida.glb: simplifica la isla (se ve de lejos en el exterior). Ejecutar con @gltf-transform instalado; GT = carpeta con node_modules
import {createRequire} from 'module'; import {pathToFileURL} from 'url';
const rq=createRequire(process.env.GT+'/x.js'),im=m=>import(pathToFileURL(rq.resolve(m)));
const {NodeIO}=await im('@gltf-transform/core'),{ALL_EXTENSIONS}=await im('@gltf-transform/extensions'),{weldPrimitive,simplifyPrimitive}=await im('@gltf-transform/functions'),{MeshoptSimplifier}=await im('meshoptimizer');
await MeshoptSimplifier.ready; const io=new NodeIO().registerExtensions(ALL_EXTENSIONS),d=await io.read(process.argv[2]); let a=0,b=0;
for(const m of d.getRoot().listMeshes()){if(!/^isla/.test(m.getName())&&!m.listParents().some(n=>/^isla/.test(n.getName?.()||'')))continue;
 for(const p of m.listPrimitives()){const n=p.getIndices().getCount()/3;a+=n;weldPrimitive(p);simplifyPrimitive(p,{simplifier:MeshoptSimplifier,ratio:.12,error:.012,lockBorder:false});b+=p.getIndices()?p.getIndices().getCount()/3:0;if(p.getIndices()&&!p.getIndices().getCount())p.dispose()}}
// texturas chicas, salvo las tabletas del tótem
const sharp=rq('sharp');for(const x of d.getRoot().listTextures()){const g=/tabletas/.test(x.getName()+x.getURI());x.setImage(await sharp(Buffer.from(x.getImage())).resize({width:g?1440:512,withoutEnlargement:true}).webp({quality:g?88:80}).toBuffer()).setMimeType('image/webp')}
(await im('@gltf-transform/extensions')).EXTTextureWebP&&d.createExtension((await im('@gltf-transform/extensions')).EXTTextureWebP).setRequired(true);
console.log('isla',a,'→',b,'triángulos');await io.write(process.argv[3],d);
