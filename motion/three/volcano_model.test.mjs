import assert from 'node:assert/strict';import{makeTerrain,createEruption}from'./volcano_model.mjs';
for(const seed of[83,93,771,2147483648]){const t=makeTerrain(seed),a=createEruption(seed,t),b=createEruption(seed,t);assert.ok(t.maxChannelRise<-.45);let q,front=0;for(let i=0;i<=720;i++){q=a.seek(i);assert.ok(q.massError===0&&q.minPuffGap>0&&q.front>=front&&q.minSlope>.15&&q.maxLavaSpeed<7);front=q.front;}
 b.seek(151);b.seek(440);assert.deepEqual(b.seek(720),q);assert.ok(q.front>850&&q.emitted>0);console.log(seed,t.peak,q.front,q.minPuffGap,q.maxLavaSpeed,q.massError);}
