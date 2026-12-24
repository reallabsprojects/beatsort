const {test}=require('node:test');const assert=require('node:assert/strict');const fs=require('node:fs');const vm=require('node:vm');
const src=fs.readFileSync(require('node:path').join(__dirname,'../ui/app.js'),'utf8');const Transport=vm.runInNewContext(src.slice(src.indexOf('class Transport {'),src.indexOf('const player=new Transport'))+'\nTransport');
class FakeAudio extends EventTarget {
 constructor(){super();this.paused=true;this.ended=false;this.duration=NaN;this.currentTime=0;this.readyState=0;this.src='';this.plays=[];}
 load(){this.currentTime=0;this.duration=NaN;this.readyState=0;this.ended=false;}
 pause(){this.paused=true;}
 play(){this.paused=false;return new Promise((resolve,reject)=>this.plays.push({resolve,reject}));}
 metadata(d){this.duration=d;this.readyState=1;this.dispatchEvent(new Event('loadedmetadata'));}
}
function setup(){let a=new FakeAudio(),errors=[];return [a,new Transport(a,e=>errors.push(e)),errors];}
test('pause preserves position; resume does not reload; stop resets',async()=>{let [a,p]=setup();p.load(1);a.metadata(30);let started=p.play();a.plays[0].resolve();await started;p.seekSeconds(12);p.pause();assert.equal(a.currentTime,12);assert.equal(p.playing,false);assert.equal(p.load(1),false);started=p.play();a.plays[1].resolve();await started;assert.equal(a.currentTime,12);p.stop();assert.equal(a.currentTime,0);assert.equal(a.paused,true);});
test('seek before metadata and clamp to duration',()=>{let [a,p]=setup();p.load(1);p.seekFraction(.75);a.metadata(40);assert.equal(a.currentTime,30);p.seekSeconds(90);assert.equal(a.currentTime,40);p.seekSeconds(-5);assert.equal(a.currentTime,0);});
test('stop while loading cancels queued seek and play',async()=>{let [a,p,errors]=setup();p.load(1);p.seekFraction(.8);let playing=p.play();p.stop();a.plays[0].reject(new Error('old play'));await playing;a.metadata(50);assert.equal(a.currentTime,0);assert.equal(p.playing,false);assert.equal(errors.length,0);});
test('rapid switch discards previous pending seek and rejected play',async()=>{let [a,p,errors]=setup();p.load(1);p.seekSeconds(10);let old=p.play();p.load(2);let next=p.play();a.plays[0].reject(new Error('old'));a.plays[1].resolve();await Promise.all([old,next]);a.metadata(15);assert.equal(a.src,'/api/audio/2');assert.equal(a.currentTime,0);assert.equal(p.playing,true);assert.equal(errors.length,0);});
test('rejected active play reports failure',async()=>{let [a,p,errors]=setup();p.load(1);let started=p.play();a.paused=true;a.plays[0].reject(new Error('decode failure'));await started;assert.equal(p.playing,false);assert.equal(errors.length,1);});
test('restore position after navigation; end clears play intent',async()=>{let [a,p]=setup();p.load(7,13);a.metadata(20);assert.equal(a.currentTime,13);let started=p.play();a.plays[0].resolve();await started;a.ended=true;a.paused=true;p.ended();assert.equal(p.playing,false);});
