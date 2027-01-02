/** Dormant exact coherent physical-masonry byte upload into selected actual facade meshes. */
import * as T from 'three';
const req=(ok,msg)=>{if(!ok)throw Error(msg)};
const sha=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join('');
function bytesWithMips(nx,ny){let n=0;while(true){n+=nx*ny*12;if(nx===1&&ny===1)return n;nx=Math.max(1,Math.floor(nx/2));ny=Math.max(1,Math.floor(ny/2));}}
async function fetchExact(url,digest,length=null){const r=await fetch(url);req(r.ok,'Missing locally generated map');const bytes=await r.arrayBuffer();req((length===null||bytes.byteLength===length)&&await sha(bytes)===digest,'Exact map byte hash mismatch');return bytes;}
function makeTexture(bytes,nx,ny,albedo){const t=new T.DataTexture(new Uint8Array(bytes),nx,ny,T.RGBAFormat,T.UnsignedByteType);t.colorSpace=albedo?T.SRGBColorSpace:T.NoColorSpace;t.flipY=false;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.wrapS=t.wrapT=T.ClampToEdgeWrapping;t.anisotropy=4;t.needsUpdate=true;return t;}
function verifyNativeUV(q){
 const geom=q.mesh.geometry,position=geom.attributes.position,n=geom.attributes.normal,uv=geom.attributes.patchUV;
 req(uv&&uv.count===position.count,'Missing exact physical patch UV');
 const f=q.f,w=f.width,h=q.p.height,ux=(f.b[0]-f.a[0])/w,uz=(f.b[1]-f.a[1])/w;
 let checked=0,maxError=0;
 for(let i=0;i<position.count;i+=3){
  if([i,i+1,i+2].some(j=>n.getX(j)*f.normal[0]+n.getZ(j)*f.normal[1]<.999))continue;
  for(let k=0;k<3;k++){const a=i+k,b=i+(k+1)%3;
   const x=(position.getX(a)-f.a[0])*ux+(position.getZ(a)-f.a[1])*uz,y=position.getY(a);
   req(Math.abs(uv.getX(a)-x/w)<2e-6&&Math.abs(uv.getY(a)-y/h)<2e-6,'Actual stone face metric UV mismatch');
   const d=Math.hypot(position.getX(b)-position.getX(a),position.getY(b)-position.getY(a),position.getZ(b)-position.getZ(a));
   const recon=Math.hypot((uv.getX(b)-uv.getX(a))*w,(uv.getY(b)-uv.getY(a))*h);
   const e=Math.abs(recon-d);maxError=Math.max(maxError,e);req(e<2e-5,'Actual patch UV derivative mismatch');checked++;
  }
 }
 req(checked>0,'No actual exterior stone triangles tested');return {checked,maxError};
}
export async function installMasonry(buildResult,{labOnly=false,manifestUrl='./patches/manifest.json',expectedManifestSHA}={}){
 req(labOnly===true,'Dormant masonry material upload only');req(/^[0-9a-f]{64}$/.test(expectedManifestSHA),'Missing exact material manifest pin');
 const raw=await fetchExact(manifestUrl,expectedManifestSHA),m=JSON.parse(new TextDecoder().decode(raw));req(m.seed===2142&&m.patches.length>=3&&m.patches.length<=6&&m.visualHold===true,'Bounded fresh seed material manifest invalid');
 const ids=new Set(),visible=new Map(buildResult.metrics.stoneCandidates.map(p=>[p.id,p])),textures=[],natives=[];
 let totalBytes=0,uvChecks=0,uvError=0,normalError=0,normalSamples=0,roughSamples=0,encodedMapChecks=0;
 for(const p of m.patches){
  req(!ids.has(p.id)&&visible.has(p.id),'Patch not unique actual camera-facing stone facade');ids.add(p.id);const q=buildResult.stoneFaces.get(p.id);
  req(q&&Math.abs(q.f.width-p.width)<1e-8&&Math.abs(q.p.height-p.height)<1e-8&&p.nx>=1&&p.ny>=1&&p.nx<=1024&&p.ny<=1024,'Patch physical envelope mismatch');
  const size=p.nx*p.ny*4;totalBytes+=bytesWithMips(p.nx,p.ny);const maps={};
  for(const role of ['albedo','normal','roughness']){const rec=p.maps[role];req(/^[A-Za-z0-9_-]+\.rgba$/.test(rec.file),'Unsafe material path');const data=await fetchExact('./patches/'+rec.file,rec.sha256,size);const a=new Uint8Array(data);
   if(role==='normal')for(let i=0;i<a.length;i+=4){const x=a[i]/255*2-1,y=a[i+1]/255*2-1,z=a[i+2]/255*2-1;normalError=Math.max(normalError,Math.abs(Math.hypot(x,y,z)-1));normalSamples++;}
   if(role==='roughness')for(let i=0;i<a.length;i+=4){req(a[i]===a[i+1]&&a[i]===a[i+2]&&a[i]>=152&&a[i]<=253,'Roughness channel mismatch');roughSamples++;}
   const tex=makeTexture(data,p.nx,p.ny,role==='albedo');maps[role]=tex;textures.push(tex);encodedMapChecks++;
  }
  const before=await sha(q.mesh.geometry.attributes.position.array.buffer);const uv=verifyNativeUV(q);uvChecks+=uv.checked;uvError=Math.max(uvError,uv.maxError);
  q.mesh.geometry.setAttribute('uv',q.mesh.geometry.attributes.patchUV.clone());
  req(await sha(q.mesh.geometry.attributes.position.array.buffer)===before,'Actual geometry changed during patch assignment');
  const mat=q.mesh.material.clone();mat.color.set(0xffffff);mat.map=maps.albedo;mat.normalMap=maps.normal;mat.roughnessMap=maps.roughness;mat.normalScale.set(1,1);mat.roughness=1;mat.needsUpdate=true;q.mesh.material=mat;natives.push(q.mesh);
 }
 req(totalBytes===m.memory.bytesRGBA8FullMipChain&&totalBytes<=48*1024**2,'Actual full mip budget exceeded');
 req(normalError<.0075&&normalSamples>500000&&roughSamples===normalSamples&&encodedMapChecks===m.patches.length*3,'Encoded physical map coherence gate');
 return {textures,meshes:natives,metrics:{selected:[...ids],selectedCount:ids.size,encodedMapChecks,totalBytes,MiB:totalBytes/1024**2,uvChecks,uvError,normalSamples,normalError,roughSamples,geometryUnchanged:true,visualHold:true}};
}
