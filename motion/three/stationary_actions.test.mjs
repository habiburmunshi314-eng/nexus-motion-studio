import {test} from 'node:test';
import assert from 'node:assert/strict';
import {validateStationaryActions} from './stationary_actions.mjs';
const good=[{frame:20,action:'crouch',amount:.82},{frame:58,action:'stand'},{frame:88,action:'jump',height:.28}];
test('bounded stationary action track is immutable and validated',()=>{
 const got=validateStationaryActions(good,141);assert.deepEqual(got,good);assert.notEqual(got,good);assert.ok(Object.isFrozen(got)&&got.every(Object.isFrozen));
 for(const track of [[{frame:1,action:'jump',height:4}],[{frame:10,action:'crouch',amount:1.5}],[{frame:20,action:'crouch',amount:.82},{frame:21,action:'jump',height:.28}],[{frame:20,action:'crouch',amount:.82},{frame:58,action:'stand'},{frame:59,action:'jump',height:.28}],[{frame:5,action:'run'}],[{frame:120,action:'jump',height:.28}]])assert.throws(()=>validateStationaryActions(track,141));
});
