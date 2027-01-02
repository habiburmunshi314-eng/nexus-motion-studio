/** Lightweight WebGL adaptation of the pinned MIT Fjord Flight's genuine
 * procedural civilian seaplane geometry and kinematic flight path. No source
 * audio, pilot character, source TSL textures or full WebGPU world. */
export function createSeaplaneFilm({T,source,seed=7,startZ=150,paint=0xa72226}){
 if(!Number.isInteger(seed)||!Number.isFinite(startZ))throw TypeError('Invalid flight seed/start');
 const {Bins,buildFuselage,buildWings,buildFloats,buildPropeller,createFjord,createSurface,createFlight}=source;
 const fixed=new Bins(),moving=new Bins();buildFuselage(fixed);buildWings(fixed,moving);buildFloats(fixed);const prop=buildPropeller(fixed,moving);
 const group=new T.Group(),color=new T.Color(paint),cream=new T.Color(0xf3e4c2),metal=new T.Color(0x9faab3),tmp=new T.Color();
 const skinMaterial=new T.MeshPhysicalMaterial({vertexColors:true,roughness:.34,metalness:.18,clearcoat:.8,clearcoatRoughness:.22});
 const hardware=new T.MeshStandardMaterial({vertexColors:true,roughness:.5,metalness:.52});const cabin=new T.MeshStandardMaterial({vertexColors:true,roughness:.85});
 const glass=new T.MeshPhysicalMaterial({color:0x527e91,roughness:.13,metalness:.14,transparent:true,opacity:.48,side:T.DoubleSide,depthWrite:false,clearcoat:.85});
 const applySkin=g=>{const p=g.attributes.aModel??g.attributes.position,part=g.attributes.aPart,c=new Float32Array(p.count*3);for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),k=part?.getX(i)??0;tmp.copy(k>=6?metal:color);if(k===0&&y>-.40&&y<-.23)tmp.copy(cream);if(k===1&&Math.abs(x)>6.3)tmp.copy(cream);if((k===2||k===3)&&z<-4.8)tmp.copy(cream);c.set([tmp.r,tmp.g,tmp.b],i*3);}g.setAttribute('color',new T.BufferAttribute(c,3));};
 const mesh=(bin,key,mat,isSkin=false)=>{const m=bin.mesh(key,mat,{cast:true,receive:true,name:key});if(m){if(isSkin)applySkin(m.geometry);group.add(m);}return m;};
 mesh(fixed,'skin',skinMaterial,true);mesh(fixed,'hardExt',hardware);mesh(fixed,'thin',hardware);mesh(fixed,'softInt',cabin);mesh(fixed,'hardInt',hardware);mesh(fixed,'glass',glass);mesh(fixed,'nav',new T.MeshStandardMaterial({vertexColors:true,emissive:0x441111,emissiveIntensity:.15}));mesh(fixed,'beacon',hardware);
 const controls={};for(const key of ['aileronL','aileronR','elevator','rudder']){const m=mesh(moving,key,skinMaterial,true),hinge=moving.hinges[key];if(!m||!hinge)throw Error('Missing source hinge '+key);m.geometry.translate(-hinge.pivot.x,-hinge.pivot.y,-hinge.pivot.z);m.position.copy(hinge.pivot);controls[key]={m,axis:hinge.axis};}
 const blades=mesh(moving,'blades',hardware);blades.position.copy(prop.hub);
 const disc=new T.Mesh(prop.disc,new T.MeshBasicMaterial({color:0xb4b8b5,transparent:true,opacity:.11,side:T.DoubleSide,depthWrite:false}));disc.position.copy(prop.hub);group.add(disc);
 const fjord=createFjord(seed),surface=createSurface(fjord),flight=createFlight({fjord,startZ});flight.jumpTo(startZ,0);
 let frame=-1,angle=.6,bank=0,pitch=0;
 const frameAt=i=>{
  if(!Number.isInteger(i)||i<frame)throw RangeError('Flight clock must advance monotonically');
  while(frame<i){
   frame++;
   if(frame>0){flight.update(1/30,0);angle=(angle+Math.PI*2*(750+flight.throttle*1450)/60/30)%(2*Math.PI);}
   const st=flight.state;
   const a=T.MathUtils.clamp((frame?st.bank-bank:0)*15+st.bank*.035,-.28,.28),e=T.MathUtils.clamp((frame?st.pitch-pitch:0)*30+st.pitch*.14,-.24,.24);bank=st.bank;pitch=st.pitch;
   controls.aileronL.m.quaternion.setFromAxisAngle(controls.aileronL.axis,-a);controls.aileronR.m.quaternion.setFromAxisAngle(controls.aileronR.axis,a);controls.elevator.m.rotation.x=e;controls.rudder.m.rotation.y=T.MathUtils.clamp(-st.yawRate*1.5,-.3,.3);
   blades.rotation.z=angle;
  }
  const st=flight.state;group.position.copy(st.position);group.quaternion.copy(st.quaternion);
  const p=st.world;
  return {frame,seed,position:[p.x,p.y,p.z],velocity:st.velocity.toArray(),speed:st.speed,propAngle:angle,bank:st.bank,pitch:st.pitch,clearance:p.y-surface.landHeight(p.x,p.z)};
 };
 return {group,frame:frameAt,flight,fjord,surface,controls};
}
