import {test} from 'node:test';import assert from 'node:assert/strict';
import {createCityFilm} from './city_film.mjs';
function f(){let steps=0,clock=0,z=0;
 const scene={nexusSeed:12,walker:{speed:0,contact:null,update(dt,m){this.speed=m.forward;z-=dt*m.forward}},camera:{position:{toArray(){return [0,1.65,z]}}},setPaused(){},setDriven(){},goTo(){},setYaw(){},setPitch(){},step(dt){steps++;clock+=dt},get clock(){return clock}};
 return {scene,steps:()=>steps};
}
test('urban scene fixed clock advances exactly once and preserves seed across cuts',()=>{const x=f(),film=createCityFilm({scene:x.scene,seed:12});film.frame(0);assert.equal(x.steps(),1);const a=film.frame(30);assert.equal(x.steps(),31);assert.ok(Math.abs(a.position[2]+1)<1e-9);assert.deepEqual(film.frame(30),a);assert.equal(x.steps(),31);assert.throws(()=>film.frame(29));});
test('reject unsupported city seed, route and inputs',()=>{const x=f();assert.throws(()=>createCityFilm({scene:x.scene,seed:13}));assert.throws(()=>createCityFilm({scene:x.scene,seed:12,start:.99}));const y=createCityFilm({scene:x.scene,seed:12});assert.throws(()=>y.frame(0,{strafe:4}));});
test('contact on an intermediate seek tick rejects the native city path',()=>{
 const x=f();const old=x.scene.walker.update;
 x.scene.walker.update=function(dt,m){old.call(this,dt,m);this.contact='parked car';};
 const film=createCityFilm({scene:x.scene,seed:12});
 film.frame(0);assert.throws(()=>film.frame(8),/contacted scene geometry at frame 1/);
});
