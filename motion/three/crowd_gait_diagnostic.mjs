// Actual previous exact source GLBs and identical triangulated near terrain,
// without expensive foliage or rendering. Verify every corrected sole tick.
import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import * as locomotion from './vendor/human-locomotion/dist/index.js';
import {landscapeField} from './landscape.mjs';
import {createGroundedCast} from './grounded_cast.mjs';
import {crowdRoutes,minimumSpacing} from './grounded_crowd.mjs';
const inventory=await fetch('./vendor/ara-human/full_repro/crowd_worlds.json').then(r=>r.json());
const entry=Object.values(inventory.worlds)[0],setting=entry.world,scene=new T.Scene();
const field=landscapeField(setting.seed,setting.biome,true),{trail,heightAt:h}=field;
const single=new URLSearchParams(location.search).get('single')==='1';
const material=new T.MeshBasicMaterial(),walkMeshes=[],trailHalfWidth=single?.8:4.2;
const zs=Array.from({length:251},(_,i)=>30-i*.4),left=Array.from({length:91},(_,i)=>-45+i*((45-trailHalfWidth)/90)),right=left.map(x=>-x).reverse(),midN=Math.ceil(2*trailHalfWidth/.4),middle=Array.from({length:midN+1},(_,i)=>-trailHalfWidth+i*(2*trailHalfWidth/midN));
for(const widths of [left,middle,right]){
 const verts=[],idx=[],n=widths.length;
 for(let j=0;j<zs.length;j++)for(let i=0;i<n;i++){const z=zs[j],x=trail(z)+widths[i];verts.push(x,h(x,z),z);if(j<zs.length-1&&i<n-1){let k=j*n+i;idx.push(k,k+1,k+n,k+1,k+n+1,k+n)}}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(verts,3));g.setIndex(idx);g.computeVertexNormals();const mesh=new T.Mesh(g,material);scene.add(mesh);walkMeshes.push(mesh);
}
const world={...field,walkMeshes,trailHalfWidth};scene.updateMatrixWorld(true);
const records=single?[entry.actors[0]]:entry.actors;
const routes=single?[null]:crowdRoutes(records.length,{startZ:19,seed:setting.seed,lead:!!entry.lead}),actors=[];
for(let i=0;i<records.length;i++){const r=records[i];actors.push(await createGroundedCast({scene,world,profile:r.profile,modelRecord:r,T,dependency:locomotion,GLTFLoader,route:routes[i],assetRoot:'./vendor/ara-human/full_repro/'}))}
window.ready=true;
window.validateWindow=(start,end)=>{
 let maxGap=0,minSpacing=Infinity,contacts=0,correctionCount=0,maxRaw=0,errors=[],steps=[];
 for(let n=start;n<end;n++){
  const states=[];
  for(let i=0;i<actors.length;i++){
   try{let r=actors[i].frame(n);states.push(r);
    for(const s of Object.values(r.sole))if(s.phase==='PLANTED')maxGap=Math.max(maxGap,Math.abs(s.minGap));
    correctionCount+=r.corrections.length;
    for(const c of r.corrections)maxRaw=Math.max(maxRaw,Math.abs(c.beforeGap));
   }catch(e){errors.push({n,i,id:actors[i].id,error:String(e)});}
  }
  if(states.length===actors.length){minSpacing=Math.min(minSpacing,minimumSpacing(states.map(x=>x.position)));contacts=states.reduce((n,x)=>n+x.contactCount,0);steps=states.map(s=>s.contactCount)}
  if(errors.length)break;
 }
 return {start,end,maxGap,minSpacing:Number.isFinite(minSpacing)?minSpacing:null,contacts,correctionCount,maxRaw,errors,steps};
}
