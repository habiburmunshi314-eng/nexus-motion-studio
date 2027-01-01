/** Original NEXUS adapter for the separately licensed WeedsJS dependency.
 * Coordinates are metres and terrain must supply the same height function as
 * the rendered mesh. The caller drives a deterministic fixed-step clock.
 */
export function createVegetationLayer({scene, dependency, terrain, biome, seed, extent=18, quality=1}) {
  if(!scene || typeof scene.add !== 'function') throw new TypeError('scene required');
  if(!terrain || typeof terrain.heightAt !== 'function') throw new TypeError('terrain height function required');
  if(!Number.isInteger(seed)) throw new TypeError('integer vegetation seed required');
  const profiles={
    forest:{style:'meadow',height:.34,density:.82,root:0x253925,fresh:0x628648,dry:0x94854e},
    mountain:{style:'meadow',height:.26,density:.60,root:0x344328,fresh:0x81964f,dry:0xa69a64},
    village:{style:'meadow',height:.23,density:.70,root:0x36442d,fresh:0x76964e,dry:0x9b8b54},
    grassland:{style:'meadow',height:.42,density:.85,root:0x304328,fresh:0x70964a,dry:0x9e8c54},
  };
  if(!profiles[biome]) return { enabled:false,update(){},dispose(){} };
  if(typeof dependency?.createGrass!=='function') throw new TypeError('WeedsJS createGrass required');
  const contacts=typeof dependency.createPlantContacts==='function' ? dependency.createPlantContacts({capacity:4}):null;
  const field=dependency.createGrass({...profiles[biome],extent,seed,quality,distance:32,
    heightAt:terrain.heightAt,
    densityAt:(x,z)=>terrain.isBare?.(x,z)?0:Math.max(0,Math.min(1,terrain.coverageAt?.(x,z)??1)),
    ...(contacts?{contacts}:{})});
  scene.add(field.group);
  let prev=0;
  return {enabled:true,field,
    update(camera,seconds,wind,actors=[]){
      if(!Number.isFinite(seconds)||seconds<prev)throw new RangeError('vegetation clock must be monotonic');
      if(contacts) {
        // Use actual foot coordinates supplied by the host; nearest capsules only.
        const p=camera.position;
        const nearby=actors.filter(a=>[a.x,a.y,a.z,a.radius,a.height].every(Number.isFinite)&&a.radius>0&&a.height>=2*a.radius)
          .sort((a,b)=>Math.hypot(a.x-p.x,a.z-p.z)-Math.hypot(b.x-p.x,b.z-p.z)).slice(0,4);
        contacts.advance(seconds-prev,nearby);
      }
      field.update(camera,seconds,wind);
      prev=seconds;
    },
    dispose(){scene.remove(field.group);field.dispose();}
  };
}
