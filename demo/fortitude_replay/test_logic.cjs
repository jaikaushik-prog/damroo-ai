// Optional Node 18+ tests of the exact standalone arithmetic and validation functions.
// No browser, web requests or user files are used.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const page=fs.readFileSync(path.join(__dirname,'Fortitude-Replay.html'),'utf8');
const read=(a,b)=>page.slice(page.indexOf(a),page.indexOf(b,page.indexOf(a)));
const logic=read('const score=', 'const factors=')+read('function validate(', 'function chart(')+read('function stressResult(','function drawStress(');
const {validate,stressResult,score}=new Function(logic+'\nreturn {validate,stressResult,score};')();
const sample=JSON.parse(fs.readFileSync(path.join(__dirname,'example.json'),'utf8'));
validate(sample);
assert.equal(score(sample.cases[0].symbols[0]),88);
assert.equal(score(sample.cases[0].symbols[1]),52);
const dev=structuredClone(sample);dev.source='development';validate(dev);
for(const corrupt of [
 x=>x.source='reserved', x=>x.source='validation', x=>x.source='live',
 x=>x.cases[0].limits.complete=59,x=>x.cases[0].gate.allowsEntry=false,
 x=>x.cases[0].symbols[0].rank=20,x=>x.cases[0].symbols[1].decision='SELL',
 x=>x.cases[0].symbols[1].path.pop(), x=>x.cases[0].ticket.quantity=-3,
 x=>x.cases[0].ticket.net+=.1, x=>x.cases[0].ticket.fills.pop(),
 x=>x.cases[0].ticket.fills[0].fee=0,x=>x.cases[0].ticket.fills[1].cashAfter=9,
 x=>x.cases[2].ticket=x.cases[0].ticket]) {
 const d=structuredClone(sample);corrupt(d);assert.throws(()=>validate(d));
}
assert.equal(stressResult(92,85,1,20).final,81743.4);
assert.equal(stressResult(92,85,2,20).final,88030.8);
assert.equal(stressResult(92,90,2,20).k,3);
assert.equal(stressResult(92,85,2,60).k,0);
let checked=0;
for(let first=86;first<=95;first++)for(let late=70;late<=first;late++)for(let bps of [20,40,60]){
 let minimum;
 for(let n=0;n<=10;n++){
  const result=stressResult(first,late,n,bps);
  const position=p=>900*((100-p)+(100+p)*bps/10000);
  const independent=(10-n)*position(first)+n*position(late);
  assert.ok(Math.abs(result.final-independent)<.00001);
  if(independent>=80000&&minimum===undefined)minimum=n;
  checked++;
 }
 assert.equal(stressResult(first,late,0,bps).k,minimum);
}
console.log('Sample and development inputs accepted. 14 invalid exports rejected. '+checked+' loss comparisons passed.');
