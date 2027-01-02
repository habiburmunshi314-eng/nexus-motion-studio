/** Adapted segment-space road markings from MIT procedural-city
 * (Craig Pearson, 2026). No source map, assets, or GPU bake required.
 * The mesh is the actual physical ground plane. */
export function roadCoordinates(x,z,a,b){
 const vx=b[0]-a[0],vz=b[1]-a[1],l=Math.hypot(vx,vz);
 if(!l)throw new Error('Degenerate segment');
 const k=Math.max(0,Math.min(1,((x-a[0])*vx+(z-a[1])*vz)/(l*l)));
 return {along:k*l,lateral:((x-a[0]-k*vx)*(-vz)+(z-a[1]-k*vz)*vx)/l};
}
export function roadMaterial(T,width,curved=false){
 const mat=new T.MeshStandardMaterial({color:0x55585a,roughness:.91,metalness:0});
 mat.onBeforeCompile=shader=>{
  shader.vertexShader=shader.vertexShader.replace('#include <common>','#include <common>\nvarying vec2 roadPos;'+(curved?'\nattribute vec2 roadCoord;':'')).replace('#include <begin_vertex>','#include <begin_vertex>\nroadPos='+(curved?'roadCoord;':'position.xz;'));
  shader.fragmentShader=shader.fragmentShader.replace('#include <common>',`#include <common>
varying vec2 roadPos;
float roadHash(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
`).replace('#include <color_fragment>',`#include <color_fragment>
float along=roadPos.y;
float lateral=abs(roadPos.x);
float grain=roadHash(floor(roadPos*75.0));
float broad=roadHash(floor(roadPos*2.0));
diffuseColor.rgb*=.83+.23*grain+.09*broad;
float center=(1.-smoothstep(.045,.080,lateral))*step(.46,fract((along+75.)/7.6));
float edge=1.-smoothstep(.04,.085,abs(lateral-${(width/2-.27).toFixed(3)}));
float paint=clamp(max(center,edge)*(.85+.15*grain),0.,1.);
diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.76,.73,.62),paint);
`);
 };
 mat.customProgramCacheKey=()=> 'segment-road-v2-'+width+'-'+curved;
 return mat;
}
