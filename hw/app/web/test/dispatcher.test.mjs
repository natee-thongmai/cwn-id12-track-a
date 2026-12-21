import {test} from 'node:test';
import assert from 'node:assert/strict';
import {pickOutbox} from '../lib/outbox.mjs';
import {dispatchItem} from '../lib/dispatcher.mjs';
import {RULES} from '../lib/rules.mjs';
test('outbox locks state and chooses normal after four urgent jobs', async () => {
 const calls=[]; const query=async (sql,args)=>{calls.push([sql,args]); if(sql.startsWith('SELECT *'))return {rows:[{paused:false,urgent_streak:4,last_seq:8}]}; if(sql.startsWith('SELECT urgent'))return {rows:[{urgent:true},{urgent:false}]}; if(sql.startsWith('SELECT i.*'))return {rows:[{id:12,seq:null}]};return {rows:[]};};
 const item=await pickOutbox(fn=>fn({query}),RULES);
 assert.equal(item.seq,9); assert.match(calls[2][0],/FOR UPDATE OF i SKIP LOCKED/);assert.deepEqual(calls[2][1],[false]);assert.deepEqual(calls[4][1],[0,9]);
});
test('retries in same worker at most three times and derives R4 from image size', async () => {
 let n=0;const calls=[]; const query=async (sql,args)=>{calls.push([sql,args]);if(sql.startsWith('UPDATE items SET attempts'))return {rows:[{attempts:++n}]};if(sql.startsWith('SELECT id'))return {rowCount:1};return {rows:[]};};let sleeps=0;
 const result=await dispatchItem({item:{id:1,width:640,height:319},query,transaction:fn=>fn({query}),rules:RULES,sleep:async()=>{sleeps++},send:async (_,attempt)=>attempt<3?{ok:false}:{ok:true,raw:{boxes:[],conf_threshold:0.25}}});
 assert.equal(result,'SUCCESS');assert.equal(n,3);assert.equal(sleeps,2);assert.equal(calls.filter(([s])=>s.startsWith('INSERT INTO attempts')).length,3);assert.equal(calls.find(([s])=>s.includes('original_status=$2'))[1][1],'INVALID');
});
test('three failed attempts finish ERROR',async()=>{let n=0;const calls=[];const query=async(sql,args)=>{calls.push([sql,args]);if(sql.startsWith('UPDATE items SET attempts'))return {rows:[{attempts:++n}]};if(sql.startsWith('SELECT id'))return {rowCount:1};return {rows:[]}};assert.equal(await dispatchItem({item:{id:2},query,transaction:fn=>fn({query}),rules:RULES,sleep:async()=>{},send:async()=>({ok:false})}),'ERROR');assert.equal(n,3);assert.equal(calls.find(([s])=>s.includes('original_status=$2'))[1][1],'ERROR')});
