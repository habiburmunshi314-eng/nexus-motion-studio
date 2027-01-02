/** Original offline diffuse-light SH projection from audited CC0 daytime sky.
 * Project low-frequency skylight only; cap direct sun radiance to avoid double
 * counting the separate directional key. Model modest lower hemisphere bounce.
 */
export const SKY_PIN={asset:'kloppenheim_05_puresky',url:'https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/kloppenheim_05_puresky_2k.hdr',sha:'e27abb53a2e14b1d791b43c182a7e86261e16cf4a284becb8904cf335c34a624',bytes:3966045,md5:'adb05080152dc9ee44ca41d6452748e4',license:'CC0-1.0'};
const lum=(r,g,b)=>.2126*r+.7152*g+.0722*b;
export async function bakeSkyProbe(T,url){
 const raw=await fetch(url).then(r=>{if(!r.ok)throw Error('Missing exact source sky');return r.arrayBuffer()});
 const sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',raw)),b=>b.toString(16).padStart(2,'0')).join('');
 if(raw.byteLength!==SKY_PIN.bytes||sha!==SKY_PIN.sha)throw Error('Changed exact sky source');
 const {HDRLoader}=await import('three/addons/loaders/HDRLoader.js'),hdri=new HDRLoader().setDataType(T.FloatType).parse(raw),{width:w,height:h,data}=hdri;
 if(w!==2048||h!==1024||data.length!==w*h*4)throw Error('Unexpected exact sky dimensions');
 const values=[];for(let y=8;y<h/2;y+=16)for(let x=8;x<w;x+=16){const i=4*(y*w+x),v=lum(data[i],data[i+1],data[i+2]);if(Number.isFinite(v)&&v>0)values.push(v);}
 values.sort((a,b)=>a-b);const median=values[Math.floor(values.length/2)];if(!Number.isFinite(median)||median<=0)throw Error('No finite skylight radiance');
 const sh=new T.SphericalHarmonics3(),basis=Array(9),dir=new T.Vector3(),color=new T.Vector3(),ground=[.23,.18,.115],n=64,m=128;let samples=0,sumWeight=0,clamped=0;
 for(let y=0;y<n;y++)for(let x=0;x<m;x++){
  const theta=Math.PI*(y+.5)/n,phi=2*Math.PI*((x+.5)/m-.5),st=Math.sin(theta),sy=Math.cos(theta),weight=st*(Math.PI/n)*(2*Math.PI/m);dir.set(Math.cos(phi)*st,sy,Math.sin(phi)*st);
  if(y<n/2){const xx=Math.floor((x+.5)*w/m),yy=Math.floor((y+.5)*h/n),i=4*(yy*w+xx),v=lum(data[i],data[i+1],data[i+2]);if(!Number.isFinite(v)||v<0)throw Error('Invalid source sky sample');const cap=Math.min(1,2.4*median/Math.max(1e-7,v));if(cap<1)clamped++;color.set(data[i],data[i+1],data[i+2]).multiplyScalar(.73*cap/median);}
  else color.set(...ground);
  T.SphericalHarmonics3.getBasisAt(dir,basis);for(let k=0;k<9;k++)sh.coefficients[k].addScaledVector(color,basis[k]*weight);sumWeight+=weight;samples++;
 }
 const coeff=sh.coefficients.map(v=>v.toArray().map(x=>Number(x.toFixed(8))));
 const irradiances=[[0,1,0],[0,-1,0],[1,0,0],[0,0,1],[-1,0,0],[0,0,-1]].map(a=>sh.getIrradianceAt(new T.Vector3(...a),new T.Vector3()).toArray());
 if(Math.abs(sumWeight-4*Math.PI)>.005||irradiances.some(a=>a.some(v=>!Number.isFinite(v)||v<.05||v>10)))throw Error('Invalid skylight irradiance coefficients');
 return {coeff,meta:{source:SKY_PIN.asset,sha,dimensions:[w,h],samples,median,clamped,ground,sumWeight,irradiances}};
}
export function installDaylight(T,scene,world,coeff){
 if(!world.dressing||coeff.length!==9||coeff.some(c=>c.length!==3||c.some(x=>!Number.isFinite(x))))throw Error('Unverified actor-free woodland daylight');
 const hemi=scene.children.find(o=>o.isHemisphereLight),sun=scene.children.find(o=>o.isDirectionalLight);
 if(!hemi||!sun||!scene.fog?.isFogExp2||scene.children.some(o=>o.isLightProbe))throw Error('Unexpected existing scene light topology');
 const before={hemi:hemi.intensity,sun:sun.intensity,ground:hemi.groundColor.clone(),fog:scene.fog.density,fogColor:scene.fog.color.clone()};
 const sh=new T.SphericalHarmonics3();coeff.forEach((c,i)=>sh.coefficients[i].set(...c));const probe=new T.LightProbe(sh,0);scene.add(probe);
 // Keep original direct sun and shadow directions fixed; preserve dark contacts.
 function toggle(on){hemi.intensity=on?1.38:before.hemi;hemi.groundColor.set(on?0x8a806c:before.ground);sun.intensity=on?2.65:before.sun;probe.intensity=on?1:0;scene.fog.density=on?.007:before.fog;scene.fog.color.set(on?0xbacddd:before.fogColor);}
 return {toggle,meta:{version:'woodland-daylight-sh-v1',hemi:1.38,sun:2.65,groundHex:'8a806c',probe:1,fog:.007,baseHemi:before.hemi,baseSun:before.sun,baseFog:before.fog,coeff,sourceSha:SKY_PIN.sha,shadowMap:[sun.shadow.mapSize.x,sun.shadow.mapSize.y]}};
}

/** Immutable 27-value bake from exact CC0 sky pin; runtime avoids HDR download. */
export const WOODLAND_SKY_COEFF=Object.freeze([[1.40494345,1.57377669,2.09539249],[0.5066664,0.84584851,1.58750646],[0.16641861,0.19050135,0.24947605],[0.13295321,0.15517828,0.21907019],[0.14745525,0.17292225,0.24766077],[0.17121569,0.20507891,0.28319886],[-0.01771699,-0.05423324,-0.14226427],[0.08774425,0.09202962,0.10416565],[-0.06956432,-0.13137042,-0.28121365]].map(c=>Object.freeze(c)));
export function installBakedWoodlandDaylight(T,scene,world){const result=installDaylight(T,scene,world,WOODLAND_SKY_COEFF);result.toggle(true);return result.meta;}
