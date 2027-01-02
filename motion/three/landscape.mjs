/** NEXUS original grid terrain + PBR ground, seeded flora and wind.
 * No terrain overlap; ground material bands share exact edge vertices.
 * WeedsJS (pinned MIT) supplies branch/leaf geometry and wind/LOD for trees.
 */
export function random(seed){let s=seed>>>0;return()=>{s=(s+0x6D2B79F5)>>>0;let z=s;z=Math.imul(z^(z>>>15),z|1);z^=z+Math.imul(z^(z>>>7),z|61);return ((z^(z>>>14))>>>0)/4294967296}}
const mix=(a,b,t)=>a+(b-a)*t, sat=t=>Math.max(0,Math.min(1,t)), smooth=t=>{t=sat(t);return t*t*(3-2*t)};
export function landscapeField(seed,biome='forest',wrap=false,site=null){
 if(!Number.isInteger(seed)||!['forest','mountain','meadow'].includes(biome))throw new Error('unsupported landscape');
 const r=random(seed),a=r()*50,b=r()*80,c=r()*190;
 const hash=(x,z)=>{let k=(Math.imul(x,0x9e3779b1)^Math.imul(z,0x85ebca6b)^seed)>>>0;k=Math.imul(k^(k>>>16),0x7feb352d)>>>0;k=Math.imul(k^(k>>>15),0x846ca68b)>>>0;return ((k^(k>>>16))>>>0)/4294967295};
 const noise=(x,z)=>{let i=Math.floor(x),j=Math.floor(z),u=smooth(x-i),v=smooth(z-j);return mix(mix(hash(i,j),hash(i+1,j),u),mix(hash(i,j+1),hash(i+1,j+1),u),v)};
 const fbm=(x,z)=>{let t=0,w=.55;for(let k=0;k<5;k++){t+=w*noise(x,z);x=x*2.03+7.7;z=z*2.01+13.3;w*=.5}return t};
 const trail=z=>.56*Math.sin(z*.073+a)+.26*Math.sin(z*.039+b);
 if(site&&(!['x','z','hx','hz','margin','y'].every(k=>Number.isFinite(site[k]))||site.hx<=0||site.hz<=0||site.margin<=0))throw Error('Invalid terrain site');
 const distance=(x,z)=>site?Math.max(Math.abs(x-site.x)-site.hx,Math.abs(z-site.z)-site.hz):Infinity;
 const extra=(x,z)=>site?.visualCorridor?.(x,z);
 const excluded=(x,z,buffer=0)=>{const q=extra(x,z);return distance(x,z)<=buffer||!!q&&q.distance<=q.halfWidth+buffer;};
 const spur=site?.spur;
 if(spur&&(!['ax','az','bx','bz','width'].every(k=>Number.isFinite(spur[k]))||spur.width<=0||Math.hypot(spur.bx-spur.ax,spur.bz-spur.az)<.1))throw Error('Invalid site spur');
 const spurDistance=(x,z)=>{if(!spur)return Infinity;const dx=spur.bx-spur.ax,dz=spur.bz-spur.az,k=sat(((x-spur.ax)*dx+(z-spur.az)*dz)/(dx*dx+dz*dz));return Math.hypot(x-spur.ax-k*dx,z-spur.az-k*dz);};
 const isSpur=(x,z)=>!!spur&&spurDistance(x,z)<=spur.width;
 const rawHeight=(x,z)=>{
  const depth=wrap?Math.abs(z):-z;
  const d=Math.max(0,depth-24),far=smooth(d/42),near=.16*(noise(x*.29,z*.29)-.5)+.16*Math.sin(z*.23+a)+.09*Math.sin(x*.45+b);
  const side=smooth((Math.abs(x-trail(z))-3)/34)*(1.3+1.7*noise(x*.047,z*.044));
  const spine=(dist,width,amp,offset)=>amp*Math.exp(-(((dist-depth)/width)**2))*(.11+.89*Math.pow(fbm(x*.009+offset,z*.012+offset),1.3));
  // Uneven distant erosion-like slopes, not a flat painted image.
  const ridge=spine(128,37,biome==='mountain'?27:19,c)+spine(255,76,biome==='mountain'?105:74,a)+spine(430,114,biome==='mountain'?230:170,b);
  const detail=far*(3*fbm(x*.064+3,z*.052+5)+1.9*noise(x*.17,z*.18));
  return near+side+far*ridge+detail;
 };
 const h=site?(x,z)=>{const base=mix(site.y,rawHeight(x,z),smooth(distance(x,z)/site.margin)),q=extra(x,z);return q&&distance(x,z)>0?mix(q.grade,base,smooth((q.distance-q.halfWidth)/q.margin)):base;}:rawHeight;
 return {trail,heightAt:h,noise,fbm,pathPhase:[a,b],excluded,spurDistance,isSpur};
}
export async function createLandscape({scene,THREE:T,dependency,seed,biome='forest',light='day',assetRoot='./assets/',quality='preview',wrap=false,trailHalfWidth=.8,forestKit=null,site=null,gaitCameraCorridor=false,mossForest=false,stationaryBackdrop=false,curledGroundFactory=null,distantReliefFactory=null,distantMaterialFactory=null,distantStandFactory=null,groundDressingFactory=null}){
 if(mossForest&&biome!=='forest')throw Error('Moss forest material requires forest biome');
 if(!Number.isFinite(trailHalfWidth)||trailHalfWidth<.8||trailHalfWidth>4.7)throw Error('Unsupported trail width');
 const field=landscapeField(seed,biome,wrap,site),relief=distantReliefFactory?.(field.heightAt,{wrap});if(relief)field.heightAt=relief.heightAt;const {trail,heightAt:h,noise,fbm,excluded,isSpur}=field,r=random(seed^0x17A35);
 const color=light==='twilight'?0xe5b984:0xc3d5e4;
 scene.background=new T.Color(color);scene.fog=new T.FogExp2(color,biome==='mountain'?.0026:.004);
 const hemi=new T.HemisphereLight(0xd7e8ff,0x787052,2.1);scene.add(hemi);
 const sun=new T.DirectionalLight(light==='twilight'?0xffc27e:0xffe7bc,3.3);sun.position.set(-16,23,11);sun.target.position.set(0,0,-12);scene.add(sun,sun.target);sun.castShadow=true;sun.shadow.mapSize.set(1024,1024);Object.assign(sun.shadow.camera,{left:-23,right:23,top:23,bottom:-23,near:1,far:90});sun.shadow.normalBias=.035;sun.shadow.bias=-.00008;
 // Sky gradient + cloud noise projected on a distant sphere using view direction.
 const sky=new T.Mesh(new T.SphereGeometry(1000,32,16),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,fog:false,uniforms:{low:{value:new T.Color(color)},high:{value:new T.Color(light==='twilight'?0x677f9e:0x6c9ccd)},time:{value:0},warm:{value:new T.Color(light==='twilight'?0xffd6b5:0xfbfbf3)}},vertexShader:`varying vec3 vDir;void main(){vDir=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,fragmentShader:`varying vec3 vDir;uniform vec3 low,high,warm;uniform float time;float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);}void main(){vec3 d=normalize(vDir);float y=max(d.y,0.);vec3 col=mix(low,high,smoothstep(.02,.8,y));vec2 p=d.xz/(y+.24)*2.8+vec2(time*.006,0.);float f=.52*n(p)+.25*n(p*2.07)+.13*n(p*4.14)+.06*n(p*8.28)+.03*n(p*16.56);float cloud=smoothstep(.55,.72,f)*smoothstep(.025,.22,y);col=mix(col,warm,cloud*.85);gl_FragColor=vec4(col,1.); #include <tonemapping_fragment>\n#include <colorspace_fragment>\n}` .replace('; #include',';\n#include') }));scene.add(sky);
 const loader=new T.TextureLoader();
 async function material(asset,color,roughness=.9){const [diff,norm,rough]=await Promise.all(['Diffuse','nor_gl','Rough'].map(k=>loader.loadAsync(assetRoot+asset+'_'+k+'.jpg')));diff.colorSpace=T.SRGBColorSpace;for(const t of [diff,norm,rough]){t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=2;}return new T.MeshStandardMaterial({map:diff,normalMap:norm,normalScale:new T.Vector2(.65,.65),roughnessMap:rough,roughness,color,vertexColors:true});}
 const [ground,path,far,rockMat]=await Promise.all([material(biome==='forest'?(mossForest?'forest_leaves_02':'forest_floor'):'aerial_grass_rock',mossForest?0x82966c:0x91a37c),material('rocky_trail',0xb9b49d),material('aerial_grass_rock',mossForest?0x82996c:0xa6ae9b),material('rocky_terrain',0x9c9987)]);
 if(distantMaterialFactory)distantMaterialFactory(T,far,rockMat);
 // Continuous, irregular transition from trail stone to dirt and leaf litter.
 // The same shader and world coordinate are used for all three adjacent strips.
 ground.onBeforeCompile=shader=>{
  Object.assign(shader.uniforms,{nexusPathMap:{value:path.map},nexusPathPhase:{value:new T.Vector2(...field.pathPhase)},nexusTrailWidth:{value:trailHalfWidth},nexusSpur:{value:new T.Vector4(site?.spur?.ax??0,site?.spur?.az??0,site?.spur?.bx??1,site?.spur?.bz??0)},nexusSpurWidth:{value:site?.spur?.width??-10}});
  shader.vertexShader=shader.vertexShader.replace('#include <common>','#include <common>\nvarying vec2 nexusTerrainPos;').replace('#include <begin_vertex>','#include <begin_vertex>\nnexusTerrainPos=position.xz;');
  shader.fragmentShader=shader.fragmentShader.replace('#include <common>',`#include <common>
 varying vec2 nexusTerrainPos;uniform sampler2D nexusPathMap;uniform vec2 nexusPathPhase;uniform float nexusTrailWidth;uniform vec4 nexusSpur;uniform float nexusSpurWidth;
 float nexusTrailHash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
 float nexusTrailNoise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(nexusTrailHash(i),nexusTrailHash(i+vec2(1,0)),f.x),mix(nexusTrailHash(i+vec2(0,1)),nexusTrailHash(i+1.),f.x),f.y);}
 float trailMix(){float z=nexusTerrainPos.y;float center=.56*sin(z*.073+nexusPathPhase.x)+.26*sin(z*.039+nexusPathPhase.y);float edge=nexusTrailWidth-.04+(nexusTrailNoise(nexusTerrainPos*2.2)-.5)*.27;vec2 d=nexusSpur.zw-nexusSpur.xy;float k=clamp(dot(nexusTerrainPos-nexusSpur.xy,d)/dot(d,d),0.,1.);float ds=length(nexusTerrainPos-nexusSpur.xy-k*d);float trunk=1.-smoothstep(edge-.15,edge+.15,abs(nexusTerrainPos.x-center));float spurEdge=nexusSpurWidth+(nexusTrailNoise(nexusTerrainPos*2.2)-.5)*.27;return max(trunk,1.-smoothstep(spurEdge-.15,spurEdge+.15,ds));}
 `).replace('#include <map_fragment>',`#ifdef USE_MAP
 vec4 baseGround=texture2D(map,vMapUv);vec4 pathGround=texture2D(nexusPathMap,vMapUv);diffuseColor*=mix(baseGround,pathGround,trailMix());
 #endif`);
 };ground.customProgramCacheKey=()=> 'nexus-trail-blend-v2';
 const walkMeshes=[],terrainMeshes=[];
 function band(zs,widths,material,farBand=false){
  const verts=[],uv=[],cols=[],idx=[],n=widths.length;
  for(let j=0;j<zs.length;j++)for(let i=0;i<n;i++){
   const z=zs[j],x=trail(z)+widths[i],y=h(x,z);verts.push(x,y,z);uv.push(x/(farBand?7.5:3.2),z/(farBand?7.5:3.2));
   const tint=new T.Color(0xffffff).multiplyScalar(.72+.28*noise(x*.15,z*.15));
   if(mossForest&&Math.abs(x-trail(z))>trailHalfWidth+2&&y<55)tint.lerp(new T.Color(0x758d5d),.25+.20*noise(x*.055,z*.055));
   if(farBand){const stony=smooth((Math.abs(h(x+1,z)-h(x-1,z))-.6)/2.8);const snow=smooth((y-70)/70);tint.lerp(new T.Color(0xb1afa3),stony*.5).lerp(new T.Color(0xd3dadd),snow*.55);}
   cols.push(tint.r,tint.g,tint.b);
   if(j<zs.length-1&&i<n-1){let k=j*n+i;idx.push(k,k+1,k+n,k+1,k+n+1,k+n)}
  }
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(verts,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setAttribute('color',new T.Float32BufferAttribute(cols,3));g.setIndex(idx);g.computeVertexNormals();const mesh=new T.Mesh(g,material);mesh.userData.nexusGrid={rows:zs.length,cols:widths.length};mesh.receiveShadow=true;scene.add(mesh);terrainMeshes.push(mesh);if(!farBand)walkMeshes.push(mesh);
 }
 const zs=Array.from({length:251},(_,i)=>30-i*.4),left=Array.from({length:91},(_,i)=>-45+i*((45-trailHalfWidth)/90)),right=left.map(x=>-x).reverse(),midN=Math.ceil(2*trailHalfWidth/.4),middle=Array.from({length:midN+1},(_,i)=>-trailHalfWidth+i*(2*trailHalfWidth/midN));
 band(zs,left,ground);band(zs,middle,ground);band(zs,right,ground);
 // Only far patch behind near plane. Same boundary row + x-coordinates ensures no z-fighting.
 const wide=[...left,...middle.slice(1),...right.slice(1)],fzs=Array.from({length:115},(_,i)=>-70-i*4);
 band(fzs,wide,far,true);
 const pzs=wrap?Array.from({length:125},(_,i)=>30+i*4).reverse():[];
 if(wrap)band(pzs,wide,far,true);
 // Outer sides from near edge, with an exact common boundary and broad x extent.
 const sideZ=[...pzs.slice(0,-1),...zs,...fzs.slice(1)],sideWidth=Array.from({length:50},(_,i)=>45+i*4.8);
 band(sideZ,sideWidth,far,true);band(sideZ,sideWidth.map(x=>-x).reverse(),far,true);
 // Real branched tree assets by seed; lighter detail in middle/distance. No trunks in camera corridor.
 const forms=biome==='mountain'?['umbrellaPine','poplar']:['broad','oak'];
 const levels=forestKit?null:forms.map((form,i)=>dependency.growLevels(form,{seed:(seed+500+i*123)>>>0,density:.7},{full:8,mid:24,low:60,far:Infinity}));
 const places=[],nearN=biome==='forest'?32:14,farN=biome==='forest'?48:20;
 for(let i=0;i<nearN;i++){const z=18-i*1.85+(r()-.5)*1.2,side=i%2?1:-1,x=trail(z)+side*(8+r()*9);places.push({at:[x,h(x,z),z],tree:i%2,scale:.58+r()*.48,turn:r()*Math.PI*2,tone:.8+r()*.25});}
 for(let i=0;i<farN;i++){const z=-55-r()*140,x=(r()-.5)*130;places.push({at:[x,h(x,z),z],tree:i%2,scale:.55+r()*.55,turn:r()*Math.PI*2,tone:.8+r()*.25});}
 if(wrap)for(let i=0;i<farN;i++){const z=24+r()*160,x=(r()-.5)*130;places.push({at:[x,h(x,z),z],tree:i%2,scale:.55+r()*.55,turn:r()*Math.PI*2,tone:.8+r()*.25});}
 const wood=new T.MeshStandardMaterial({vertexColors:true,roughness:.96}),leaves=new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide,roughness:.9});
 const safePlaces=site?places.filter(p=>!excluded(p.at[0],p.at[2],4)):places;
 const grove=forestKit?await forestKit({scene,places:safePlaces,seed,heightAt:h,trail,trailHalfWidth,terrainMeshes,excluded,gaitCameraCorridor,stationaryBackdrop}):dependency.createGrove(levels,safePlaces,{wood,leaves,cull:true});if(!forestKit)scene.add(grove.group);
 let mature=null,maturePlaces=[];if(!forestKit&&dependency.growTree&&dependency.createMatureGrove){const kinds=['oak','birch'].map((n,i)=>dependency.growTree(n,{detail:'mature',height:9+i,seed:seed+97+i*63,age:.55}));const close=[];for(let i=0;i<6;i++){const z=5-i*6.5,x=trail(z)+(i%2?1:-1)*(Math.max(gaitCameraCorridor?8.5:4.9,trailHalfWidth+1.0)+r()*2.5);if(!excluded(x,z,4))close.push({at:[x,h(x,z),z],tree:i%2,scale:.75+r()*.25,turn:r()*6.28,tone:1})}maturePlaces=close;mature=dependency.createMatureGrove(kinds,close,{reach:[10,60]});scene.add(mature.group);}
 const distantStands=distantStandFactory?.({scene,THREE:T,seed,trail,terrainMeshes,places:grove.rootAnchors??safePlaces});
 const dressing=groundDressingFactory?await groundDressingFactory({scene,THREE:T,seed,terrainMeshes,walkMeshes,heightAt:h,trail,trailHalfWidth,excluded,isSpur,places:[...(grove.rootAnchors??safePlaces),...maturePlaces]}):null;
 let dressingBlockedGroundSamples=0;
 const propBlocked=(x,z,margin=0)=>{const blocked=!!dressing?.exclude(x,z,margin);if(blocked)dressingBlockedGroundSamples++;return blocked;};

 // Low geometry blade clusters with shader animation; actual 3D blades, not billboards.
 const bladeP=[],bladeC=[],bladeI=[];
 for(let b=0;b<9;b++){const angle=r()*Math.PI*2,bx=(r()-.5)*.19,bz=(r()-.5)*.19,w=.004+r()*.013,H=.14+r()*.22,dx=Math.cos(angle),dz=Math.sin(angle),k=bladeP.length/3;
  for(let s=0;s<3;s++){let q=s/2,bend=q*q*.11;for(const side of [-1,1]){bladeP.push(bx+dx*w*(1-q*.85)*side+dz*bend,H*q,bz+dz*w*(1-q*.85)*side+dx*bend);let col=new T.Color().setRGB(.065+.085*q,.13+.19*q,.024+.042*q);bladeC.push(col.r,col.g,col.b)}}
  bladeI.push(k,k+1,k+2,k+1,k+3,k+2,k+2,k+3,k+4,k+3,k+5,k+4);
 }
 const grassG=new T.BufferGeometry();grassG.setAttribute('position',new T.Float32BufferAttribute(bladeP,3));grassG.setAttribute('color',new T.Float32BufferAttribute(bladeC,3));grassG.setIndex(bladeI);grassG.computeVertexNormals();
 const windTime={value:0},grassMat=new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide,roughness:1});
 grassMat.onBeforeCompile=s=>{s.uniforms.uTime=windTime;s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nuniform float uTime;').replace('#include <begin_vertex>',`#include <begin_vertex>\nfloat sway=sin(uTime*2.0+instanceMatrix[3].x*.43+instanceMatrix[3].z*.55)*.19; transformed.x+=sway*position.y*position.y*2.; transformed.z+=sway*position.y*position.y;`)};
 const N=quality==='preview'?24000:40000,o=new T.Object3D(),tiles=new Map();let j=0;
 for(let i=0;i<N*2&&j<N;i++){const z=18-r()*(i%3===0?65:36),x=(r()-.5)*(i%3===0?45:25);if(excluded(x,z)||isSpur(x,z)||propBlocked(x,z)||Math.abs(x-trail(z))<trailHalfWidth+.03+r()*.22||noise(x*.6,z*.6)<.19)continue;o.position.set(x,h(x,z)-.01,z);o.rotation.set(0,r()*Math.PI*2,0);o.scale.setScalar(.55+r()*.75);o.updateMatrix();const key=Math.floor(x/6)+','+Math.floor(z/6);if(!tiles.has(key))tiles.set(key,[]);tiles.get(key).push([o.matrix.clone(),new T.Color().setScalar(.67+r()*.63)]);j++}
 // The original grass pass was one-sided (z<=18); the front camera
 // exposed a bare midground. Add rooted, scattered patches on the fine
 // terrain grid only, keeping the existing travel/camera corridor empty.
 let mossUnderstory=0,mossGroundSamples=0,mossGroundError=0;const mossRay=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0));
 function probeMoss(x,z){if(mossUnderstory%500!==0)return;scene.updateMatrixWorld(true);mossRay.ray.origin.set(x,h(x,z)+2,z);const hit=mossRay.intersectObjects(walkMeshes,false)[0];if(!hit)throw Error('Moss patch outside fine terrain');mossGroundSamples++;mossGroundError=Math.max(mossGroundError,Math.abs(hit.point.y-h(x,z)));}
 if(mossForest){
  for(let i=0;i<24000&&mossUnderstory<10500;i++){
   const z=17+r()*12,x=(r()-.5)*68;if(excluded(x,z)||isSpur(x,z)||propBlocked(x,z)||Math.abs(x-trail(z))<trailHalfWidth+.7||noise(x*.39,z*.48)<.37)continue;
   probeMoss(x,z);o.position.set(x,h(x,z)-.015,z);o.rotation.set(0,r()*Math.PI*2,0);o.scale.setScalar(.7+r()*.72);o.updateMatrix();
   const key=Math.floor(x/6)+','+Math.floor(z/6);if(!tiles.has(key))tiles.set(key,[]);tiles.get(key).push([o.matrix.clone(),new T.Color().setRGB(.65+r()*.3,.81+r()*.18,.65+r()*.3)]);mossUnderstory++;
  }
  for(let i=0;i<18000&&mossUnderstory<15000;i++){
   const z=10-r()*69,x=(i%2?1:-1)*(15+r()*27);if(excluded(x,z)||isSpur(x,z)||propBlocked(x,z)||noise(x*.39,z*.48)<.43)continue;
   probeMoss(x,z);o.position.set(x,h(x,z)-.015,z);o.rotation.set(0,r()*Math.PI*2,0);o.scale.setScalar(.6+r()*.65);o.updateMatrix();
   const key=Math.floor(x/6)+','+Math.floor(z/6);if(!tiles.has(key))tiles.set(key,[]);tiles.get(key).push([o.matrix.clone(),new T.Color().setScalar(.66+r()*.3)]);mossUnderstory++;
  }
 }
 let stationaryBackdropGrass=0,backdropGroundSamples=0,backdropGroundError=0;
 if(stationaryBackdrop){
  for(let i=0;i<18000&&stationaryBackdropGrass<9000;i++){
   const z=16+r()*13,x=(r()-.5)*58;
   if(excluded(x,z)||propBlocked(x,z)||noise(x*.39,z*.48)<.30||Math.abs(x-trail(z))<trailHalfWidth+.5&&z<19)continue;
   if(stationaryBackdropGrass%500===0){scene.updateMatrixWorld(true);mossRay.ray.origin.set(x,h(x,z)+2,z);const hit=mossRay.intersectObjects(walkMeshes,false)[0];if(!hit)throw Error('Backdrop grass outside exact terrain');backdropGroundSamples++;backdropGroundError=Math.max(backdropGroundError,Math.abs(hit.point.y-h(x,z)));}
   o.position.set(x,h(x,z)-.015,z);o.rotation.set(0,r()*Math.PI*2,0);o.scale.setScalar(.65+r()*.82);o.updateMatrix();
   const key=Math.floor(x/6)+','+Math.floor(z/6);if(!tiles.has(key))tiles.set(key,[]);tiles.get(key).push([o.matrix.clone(),new T.Color().setScalar(.69+r()*.55)]);stationaryBackdropGrass++;
  }
  if(stationaryBackdropGrass<8000||backdropGroundError>.08)throw Error('Stationary backdrop ground proof failed');
 }
 const curled=curledGroundFactory?curledGroundFactory({scene,tiles,field,walkMeshes,trailHalfWidth,seed,sunLight:sun,stationaryBackdrop}):null;
 for(const entries of curled?[]:tiles.values()){const grass=new T.InstancedMesh(grassG,grassMat,entries.length);entries.forEach(([a,c],i)=>{grass.setMatrixAt(i,a);grass.setColorAt(i,c)});grass.computeBoundingSphere();grass.boundingSphere.radius+=.4;grass.receiveShadow=true;if(dressing)grass.userData.nexusDressingGrass=true;scene.add(grass);}
 // stones rooted in same h. Low poly but actual textured geometry and silhouettes.
 const rockG=new T.IcosahedronGeometry(1,1),rp=rockG.attributes.position;for(let i=0;i<rp.count;i++){const x=rp.getX(i),y=rp.getY(i),z=rp.getZ(i),k=.8+.2*noise(x*8+3,z*8+5);rp.setXYZ(i,x*k,y*k*.67,z*k)}rockG.computeVertexNormals();rockG.setAttribute('color',new T.Float32BufferAttribute(Array(rp.count*3).fill(1),3));
 const rocks=new T.InstancedMesh(rockG,rockMat,85);for(let i=0;i<85;i++){const z=15-r()*55,x=trail(z)+(r()<.5?-1:1)*(trailHalfWidth+.25+r()*13),s=.07+Math.pow(r(),3)*.8;if(excluded(x,z)||isSpur(x,z)||propBlocked(x,z)){o.scale.setScalar(0);o.position.set(x,-999,z);o.updateMatrix();rocks.setMatrixAt(i,o.matrix);continue;}o.position.set(x,h(x,z)+s*.14,z);o.rotation.set(r()*.3,r()*6.28,r()*.3);o.scale.set(s,s*(.55+r()*.4),s*(.7+r()*.6));o.updateMatrix();rocks.setMatrixAt(i,o.matrix);rocks.setColorAt(i,new T.Color().setScalar(.7+r()*.28))}rocks.receiveShadow=true;rocks.castShadow=true;scene.add(rocks);
 let features=0,rockFailures=0;
 if(!dressing&&dependency.createRockFeature&&dependency.addTriplanarProjection){
  const solid=rockMat.clone();dependency.addTriplanarProjection(solid,{metresPerTile:2.1,normalStrength:.95,strata:0});
  const talusMaterial=new T.MeshStandardMaterial({color:0x77756b,roughness:1});
  const ranges=[{z:-8,side:1,radius:1.4,kind:'rockfield',type:'granite'},{z:-24,side:-1,radius:2.1,kind:'rockfield',type:'limestone'}];
  if(biome==='mountain')ranges.push({z:-44,side:1,radius:4,kind:'cliff',type:'limestone'});
  for(const [i,feature] of ranges.entries()){
   const x=trail(feature.z)+feature.side*(feature.radius+Math.max(3.2,trailHalfWidth+.8));
   if(excluded(x,feature.z,feature.radius)||propBlocked(x,feature.z,feature.radius))continue;
   for(let attempt=0;attempt<3;attempt++){try{
    dependency.createRockFeature({scene,THREE:T,dependency,heightAt:h,material:solid,talusMaterial,seed:(seed+i*23+193+attempt*7919)>>>0,rockType:feature.type,kind:feature.kind,center:[x,feature.z],radius:feature.radius*(1-attempt*.12),height:3});
    features++;break;
   }catch(e){if(!String(e).includes('topology validation failed'))throw e;rockFailures++;}}
  }
 }
 return {...field,walkMeshes,terrainMeshes,trailHalfWidth,dressing,counts:{trees:safePlaces.length,grass:j,grassTiles:tiles.size,...(mossForest?{mossUnderstory,mossGroundSamples,mossGroundError}:{}),...(stationaryBackdrop?{stationaryBackdropGrass,backdropGroundSamples,backdropGroundError}:{}),rocks:features,rockFailures,...(curled?.counts??{}),...(relief?.stats??{}),...(distantStands?.stats??{}),...(dressing?{...dressing.stats,dressingBlockedGroundSamples}:{}),...(grove.counts??{})},update(camera,t){sky.position.copy(camera.position);sky.material.uniforms.time.value=t;windTime.value=t;curled?.update(camera,t);grove.update(camera,t,{x:.55,z:.25});mature?.update(camera,t,{x:.55,z:.25});}};
}
