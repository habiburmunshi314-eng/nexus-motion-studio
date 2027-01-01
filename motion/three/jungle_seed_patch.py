"""Render-only patch for a pinned MIT Jungle Trail checkout, no source audio.
Checks each exact upstream anchor before changing; used only in isolated lab.
"""
from pathlib import Path
import subprocess,sys
root=Path(sys.argv[1]).resolve()
pin='89820b205d515dbbc1fc084b532d5d7e289ab5b1'
if subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip()!=pin:raise ValueError('Jungle source pin mismatch')
def patch(relative,replacements):
 p=root/relative
 s=p.read_text()
 for a,b in replacements:
  if s.count(a)!=1:raise ValueError(f'Patch anchor mismatch: {relative}: {a[:60]}')
  s=s.replace(a,b)
 p.write_text(s)
patch('src/main.js',[
("import { Ambience } from './audio/engine.js';","class Ambience {setWaterfallPosition(){} update(){} setPaused(){} dispose(){}} // NEXUS render-only: no synthesized score or source audio"),
("    this.pinnedTier = TIER_ORDER.includes",'''    const query=new URLSearchParams(location.search);
    this.seed=Number(query.get('seed')??7717)>>>0;
    const value=JSON.parse(query.get('profile')??'{}');
    this.profile={id:String(value.id??'lab'),height_m:Math.max(1.45,Math.min(1.95,Number(value.height_m)||1.79)),build:Math.max(.86,Math.min(1.1,Number(value.build)||1)),hair_style:['short','cropped','long'].includes(value.hair_style)?value.hair_style:'short',skin:Number(value.skin??0xb88061)>>>0,hair:Number(value.hair??0x35251d)>>>0,shirt:Number(value.shirt??0x456070)>>>0,trousers:Number(value.trousers??0x403d3b)>>>0};
    this.pinnedTier = TIER_ORDER.includes'''),
("new Trail();","new Trail(this.seed);"),
("new RuinPlan(this.trail);","new RuinPlan(this.trail,this.seed^51707);"),
("new Terrain(this.trail, undefined, this.ruinPlan)","new Terrain(this.trail, this.seed^20260801, this.ruinPlan)"),
("undefined, this.collision);","this.seed^8823, this.collision);"),
("new Vegetation(this.renderer, this.terrain, this.trail, undefined,","new Vegetation(this.renderer, this.terrain, this.trail, this.seed^7717,"),
("new PlayerBody(this.renderer, this.walker, { tier: this.tier });","new PlayerBody(this.renderer, this.walker, { tier: 'high', profile:this.profile });"),
])
patch('src/world/path.js',[
('constructor() {\n    this.curve', 'constructor(seed=0) {\n    let state=seed>>>0;const next=()=>{state=(Math.imul(state,1664525)+1013904223)>>>0;return state/4294967296};\n    this.curve'),
('CONTROL.map(([x, z]) => new THREE.Vector3(x, 0, z)),','CONTROL.map(([x, z],i) => new THREE.Vector3(x+(i>0&&i<11?(next()-.5)*5:0), 0, z)),')
])
patch('src/player/body.js',[
("constructor(renderer, walker, { tier = 'high' } = {}) {","constructor(renderer, walker, { tier = 'high', profile = null } = {}) {\n    this.profile=profile;"),
("    this._buildGeometry();\n    this.setQuality(tier);",'''    this._buildGeometry();
    if(profile){
      const h=profile.height_m/1.79;
      this.root.scale.set(h*profile.build,h,h);
      for(const name of ['shirt','trousers','skin','hair']){
       const col=new THREE.Color(profile[name]&0xffffff);
       col.multiplyScalar(1/Math.max(.16,col.r,col.g,col.b));
       col.lerp(new THREE.Color(1,1,1),.32);
       this.mat[name].color.copy(col);
      }
    }
    this.setQuality(tier);'''),
("    addEllipsoid(H.hair, bi.head, new THREE.Vector3(0, 1.690, 0.103),","    if(!this.profile||this.profile.hair_style==='long'){\n    addEllipsoid(H.hair, bi.head, new THREE.Vector3(0, 1.690, 0.103),"),
("      new THREE.Euler(-0.10, 0, 0.08));\n\n    /* The pelvis","      new THREE.Euler(-0.10, 0, 0.08));\n    }\n\n    /* The pelvis"),
])
print('Patched pinned source: seeded path, terrain/vegetation, profile outfit/height/hair, no audio imports.')
