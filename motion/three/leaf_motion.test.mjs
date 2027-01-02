import assert from 'node:assert/strict';import{sim}from'./leaf_motion.mjs';
for(const seed of [93,101]){const sources=[{x:0,y:7,z:2,r:3},{x:3,y:8,z:-5,r:2}],a=sim(seed,sources),b=sim(seed,sources);let prior=0;
for(let n=1;n<=600;n++){const s=a.seek(n);assert.ok(s.minClearance>=0&&s.maxSpeed<4);assert.ok(s.landed>=prior);prior=s.landed;}
const s=a.seek(600);b.seek(139);b.seek(363);assert.deepEqual(b.seek(600),s);assert.ok(s.landed>0&&s.landed<96);console.log(seed,s.landed,s.maxSpeed,s.minClearance,s.moved);}
