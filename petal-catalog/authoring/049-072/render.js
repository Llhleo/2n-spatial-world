import * as T from 'three'; import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const ren=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});ren.setSize(416,416);ren.setClearColor(0,0);ren.outputColorSpace=T.SRGBColorSpace;
const loader=new GLTFLoader();
window.cap=async (f,sign)=>{
 const dim=f.includes('/072-')?1024:416;ren.setSize(dim,dim);let scene=new T.Scene(),o=(await loader.loadAsync(f)).scene; scene.add(o); let box=new T.Box3().setFromObject(o),s=box.getSize(new T.Vector3()),c=box.getCenter(new T.Vector3()),w=Math.max(s.x,s.y,s.z)*0.72,cam=new T.OrthographicCamera(-w,w,w,-w,.001,w*20);
 let orig=[],un=[],mesh=[],stats={};o.traverse(v=>{if(v.isMesh){mesh.push(v);orig.push(v.material);un.push(new T.MeshBasicMaterial({map:v.material.map,color:v.material.color,vertexColors:v.material.vertexColors,transparent:v.material.transparent,opacity:v.material.opacity,alphaTest:v.material.alphaTest,side:v.material.side}));}}); 
 scene.add(new T.HemisphereLight(0xfff7ee,0xd5e2ef,2.10));let l=new T.DirectionalLight(0xfff8ed,2.1);l.position.set(2,3,4);scene.add(l);let l2=new T.DirectionalLight(0xc6def2,1.1);l2.position.set(-2,1,-4);scene.add(l2);
 let imgs={},views={};for(let [k,d] of Object.entries({front:[0,0,sign],oblique:[.84,.32,.65*sign],side:[1,.02,.025*sign],back:[-.35,.2,-sign]})){
 mesh.forEach((m,i)=>m.material=k=='front'?un[i]:orig[i]);cam.position.copy(c).add(new T.Vector3(...d).normalize().multiplyScalar(w*5));cam.lookAt(c);ren.render(scene,cam);imgs[k]=ren.domElement.toDataURL();
 let gl=ren.getContext(),px=new Uint8Array(dim*dim*4);gl.readPixels(0,0,dim,dim,gl.RGBA,gl.UNSIGNED_BYTE,px);let coverage=0;for(let i=3;i<px.length;i+=4)if(px[i]>8)coverage++;
 views[k]={pixels:coverage,triangles:ren.info.render.triangles,error:gl.getError()};}
 let result={webgl2:ren.capabilities.isWebGL2,meshes:mesh.length,extent:[s.x,s.y,s.z],views,images:imgs};mesh.forEach((m,i)=>{m.geometry.dispose();un[i].dispose();orig[i].dispose()});return result;
};
