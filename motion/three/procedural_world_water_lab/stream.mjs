/** Original dormant local stream geometry. Uses actual script terrain dry
 * precursor, explicitly carves channel and attaches water. No full far
 * hydrological network, flow simulation, actor animation or render approval. */
import {buildTerrainWorld} from '../procedural_world_terrain_lab/terrain.mjs';
const require=(x,m)=>{if(!x)throw Error(m)};
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));const smooth=x=>{x=clamp(x);return x*x*(3-2*x)};const mix=(a,b,t)=>a+(b-a)*t;
function rayY(T,meshes,x,z,top,bottom){const r=new T.Raycaster(new T.Vector3(x,top,z),new T.Vector3(0,-1,0),0,top-bottom);return r.intersectObjects(meshes,false)[0]?.point.y??null;}
export function buildStreamWorld(T,w,{labOnly=false}={}){
 require(labOnly===true,'Dormant lab only');require(w?.water==='stream','Require explicit script stream; pond or dry not supported');require(Array.isArray(w.objects)&&!w.objects.length,'HOLD stream+prop binding');require(['temperate_forest','tropical_forest','grassland'].includes(w.biome),'HOLD steep mountain stream hydrology');
 // Use exact deterministic dry precursor as input only, not as successful
 // substitution for the script's water. Output binding includes actual water.
 const dry=buildTerrainWorld(T,{...w,water:'none'},{labOnly:true}),meshes=dry.meshes,half=w.extent_m/2,step=w.extent_m/72;
 require(half>=18&&half<=90,'HOLD unverified stream world extent');
 const side=w.seed%2===0?1:-1,phase=(w.seed%719)*Math.PI/360,waterHalf=Math.max(1.8,step*2.2),offset=Math.max(half*.25,waterHalf+3*step+2),amp=Math.min(1.25,half*.025);
 const center=z=>side*(offset+amp*Math.sin(z/(half*.50)+phase)),top=dry.stats.actualBounds.maxY+10,bottom=dry.stats.actualBounds.minY-10,base=rayY(T,meshes,center(0),0,top,bottom);
 require(Number.isFinite(base)&&offset-amp-waterHalf>2&&offset+amp+waterHalf+4*step<half,'HOLD stream cannot preserve dry central route and local banks');
 const waterY=z=>base-.20+.008*z,bedDepth=.70,bankHeight=.40,inner=waterHalf+1.1*step,crest=inner+1.1*step,outer=crest+1.4*step;
 function carved(x,z,y){const dx=Math.abs(x-center(z)),dz=Math.max(0,Math.abs(z)-half);if(dx>=outer||dz>=3*step)return y;
  const wy=waterY(z),target=dx<=inner?wy-bedDepth:dx<crest?mix(wy-bedDepth,wy+bankHeight,smooth((dx-inner)/(crest-inner))):Math.max(y,wy+bankHeight);
  const blendX=dx<=crest?1:1-smooth((dx-crest)/(outer-crest)),blendZ=1-smooth(dz/(3*step));return mix(y,target,blendX*blendZ);
 }
 let changed=0,sharedPositionError=0,sharedNormalError=0;const seen=new Map();
 for(const mesh of meshes){const g=mesh.geometry,p=g.attributes.position,n=g.attributes.normal;
  for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i),y=p.getY(i),nx=n.getX(i),ny=n.getY(i),nz=n.getZ(i),h=carved(x,z,y);if(Math.abs(y-h)>1e-8){changed++;const dx=-nx/ny,dz=-nz/ny,e=.04;
    const gx=(carved(x+e,z,y+dx*e)-carved(x-e,z,y-dx*e))/(2*e),gz=(carved(x,z+e,y+dz*e)-carved(x,z-e,y-dz*e))/(2*e),len=Math.hypot(gx,1,gz);p.setY(i,h);n.setXYZ(i,-gx/len,1/len,-gz/len);}
   const key=x+':'+z,row=[p.getY(i),n.getX(i),n.getY(i),n.getZ(i)],prior=seen.get(key);if(prior){sharedPositionError=Math.max(sharedPositionError,Math.abs(row[0]-prior[0]));sharedNormalError=Math.max(sharedNormalError,Math.hypot(...row.slice(1).map((v,j)=>v-prior[j+1])));}else seen.set(key,row);
  }p.needsUpdate=true;n.needsUpdate=true;g.computeBoundingBox();g.computeBoundingSphere();mesh.updateMatrixWorld(true);
 }
 require(changed>50&&sharedPositionError===0&&sharedNormalError===0,'Actual carved terrain seam or channel geometry failed');
 // Local reach goes through both declared local-world boundaries. No claim
 // about the continuation in the distant square, river source or ocean outlet.
 const v=[],uv=[],indices=[],segments=72,cols=5;
 for(let j=0;j<=segments;j++){const z=-half+2*half*j/segments;for(let i=0;i<cols;i++){let x=center(z)-waterHalf+2*waterHalf*i/(cols-1);v.push(x,waterY(z),z);uv.push((i/(cols-1))*2*waterHalf,z);if(j<segments&&i<cols-1){let k=j*cols+i;indices.push(k,k+cols,k+1,k+1,k+cols,k+cols+1);}}}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(v,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(indices);g.computeVertexNormals();g.computeBoundingBox();g.computeBoundingSphere();const water=new T.Mesh(g,new T.MeshStandardMaterial({color:0x356d6f,roughness:.22,side:T.FrontSide}));water.name='script-stream-debug-not-simulated';water.updateMatrixWorld(true);
 let minDepth=Infinity,maxDepth=0,probes=0,bankMin=Infinity,bankProbes=0;const p=g.attributes.position,checkDepth=(x,z,y)=>{const terrain=rayY(T,meshes,x,z,top,bottom);require(Number.isFinite(terrain),'Water crosses missing actual terrain');const d=y-terrain;minDepth=Math.min(minDepth,d);maxDepth=Math.max(maxDepth,d);probes++;};
 // Every actual water mesh vertex, plus every face centroid, not analytic
 // height alone. Actual water surface must remain above rendered bed.
 for(let i=0;i<p.count;i++)checkDepth(p.getX(i),p.getZ(i),p.getY(i));
 for(let k=0;k<indices.length;k+=3){const i=indices[k],j=indices[k+1],l=indices[k+2];checkDepth((p.getX(i)+p.getX(j)+p.getX(l))/3,(p.getZ(i)+p.getZ(j)+p.getZ(l))/3,(p.getY(i)+p.getY(j)+p.getY(l))/3);}
 for(let j=0;j<=24;j++){let z=-half+2*half*j/24;for(const s of [-1,1]){const x=center(z)+s*(crest+.15*step),y=rayY(T,meshes,x,z,top,bottom);require(Number.isFinite(y),'Missing stream bank');bankMin=Math.min(bankMin,y-waterY(z));bankProbes++;}}
 require(minDepth>.10&&maxDepth<2&&bankMin>.05,'Actual channel depth or bank clearance HOLD: '+JSON.stringify({minDepth,maxDepth,bankMin,step}));
 // Surface decreases monotonically along -Z. This is a gravity-flow
 // prerequisite, not a velocity/viscosity/fluid simulation or water material.
 const actualFall=p.getY((segments)*cols)-p.getY(0);for(let j=1;j<=segments;j++)require(p.getY(j*cols)>p.getY((j-1)*cols),'Actual water surface nonmonotonic');require(Math.abs(actualFall-(waterY(half)-waterY(-half)))<1e-5,'Actual surface slope differs');
 const stats={worldId:w.id,seed:w.seed,localReachM:2*half,centerAtOrigin:[center(0),0],waterHalfWidthM:waterHalf,actualWaterProbes:probes,actualDepthMin:minDepth,actualDepthMax:maxDepth,actualBankProbes:bankProbes,actualBankClearanceMin:bankMin,changedTerrainVertices:changed,sharedPositionError,sharedNormalError,surfaceFallM:actualFall,surfaceDownhillDirection:[0,0,-1],waterTriangles:indices.length/3,farHydrologicalConnectionVerified:false};
 return{status:'actual_local_stream_geometry_only_not_fluid',meshes,binding:{worldId:w.id,seed:w.seed,terrain:meshes,props:{},obstacles:[],water:[water]},stats,renderAuthorized:false,fluidMotionVerified:false,visualVerified:false};
}
