import {readFileSync} from 'node:fs';import assert from 'node:assert/strict';import {variantProfile,structuralFinishes,timberBraces,roofVariant} from './facade_variants.mjs';
const data=JSON.parse(readFileSync(process.argv[2],'utf8')),pmap=new Map(data.plan.plots.map(p=>[p.id,p]));let n=0,braces=0,halfhip=0,roofTriangles=0;const fam=new Set;
for(const b of data.facade.buildings){const p=pmap.get(b.id),profile=variantProfile(data.plan.seed,p.id,p.stories);assert.deepEqual(profile,variantProfile(data.plan.seed,p.id,p.stories));fam.add(profile.family);
 for(const f of b.facades){const split=structuralFinishes(f,p,profile);assert.ok(split.length>=f.wall_panels.length);braces+=timberBraces(f,p,profile).length;n++;}
 const q=roofVariant(p,b.roof,profile);if(profile.roofType==='halfHip')halfhip++;
 for(const face of q.faces){assert.ok(face.length>=3);const a=q.verts[face[0]];for(let i=1;i+1<face.length;i++){const u=q.verts[face[i]].map((v,j)=>v-a[j]),v=q.verts[face[i+1]].map((v,j)=>v-a[j]);assert.ok(Math.hypot(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])>1e-5);roofTriangles++;}}
 for(const [x,y,z] of q.verts){assert.ok(Math.abs(x)<=p.width/2+b.roof.overhang_m+1e-8&&Math.abs(z)<=p.depth/2+b.roof.overhang_m+1e-8&&y>=b.roof.eave_m-1e-8&&y<=b.roof.ridge_m+1e-8);}
}
assert.equal(fam.size,4);assert.ok(halfhip>=2&&braces>=50);console.log(JSON.stringify({families:[...fam],halfhip,braces,roofTriangles,wallAreaChecks:n}));
