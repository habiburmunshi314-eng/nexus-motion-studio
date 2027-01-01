/** NEXUS character adapter for a pinned Roamwright dependency.
 * Mid/wide-shot proxy only; not a photoreal close-up or terrain IK solver.
 * Keeps character identity independent of individual shot timing/lighting.
 */
export function createActor({scene, THREE, dependency, profile, detail=0}) {
  if(!profile || !Number.isInteger(profile.seed) || typeof profile.id!=='string') throw new TypeError('stable actor identity required');
  if(!(profile.height_m>=.9 && profile.height_m<=2.3)) throw new RangeError('height must be in metres');
  const {createPerson,todaysGarments}=dependency;
  const body=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.82});
  const hair=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.9,side:THREE.DoubleSide});
  const historical=profile.wardrobe==='historical';
  const footwear=historical?{cut:'boots',colour:0x332923,top:.18}:{cut:'shoes',colour:0x332d28};
  const wears=historical
    ? [{cut:'hose',colour:profile.trousers},{cut:'tunic',colour:profile.shirt},footwear]
    : [{cut:'jeans',colour:profile.trousers},{cut:'buttoned shirt',colour:profile.shirt,pocket:true,cuffs:true},footwear];
  const person=createPerson({seed:profile.seed,skin:profile.skin,hair:profile.hair,age:profile.age,build:profile.build,
    size:profile.height_m/1.8,fem:profile.female,hairStyle:profile.hair_style,wears},
    {detail,material:body,head:()=>({flesh:body,hair}),kinds:todaysGarments()});
  person.group.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;}});
  scene.add(person.group);
  let motion=person.move('stand');
  return {id:profile.id,person,group:person.group,
    setAction(name,pace=1){
      if(!['stand','walk','run'].includes(name))throw new Error('unverified actor action');
      motion=person.move(name,{pace});return motion.travels??0;
    },
    frame(seconds,eye,{x=0,y=0,z=0,yaw=0,travel=true}={}){
      if(!Number.isFinite(seconds)||seconds<0) throw new RangeError('finite absolute seconds required');
      const distance=travel?(motion.travels??0)*seconds:0;
      person.group.position.set(x+Math.sin(yaw)*distance,y,z+Math.cos(yaw)*distance);
      person.group.rotation.y=yaw; person.update(seconds,eye);
    },
    dispose(){scene.remove(person.group);person.dispose();body.dispose();hair.dispose();}
  };
}
