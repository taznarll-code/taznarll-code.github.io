// Tests the actual calculator JS in a simulated DOM, not a browser.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const root=path.resolve(__dirname,'..');
const elements=new Map();
const get=id=>{
  if(!elements.has(id))elements.set(id,{valueAsNumber:NaN,value:'',textContent:'',events:{},addEventListener(event,fn){this.events[event]=fn;}});
  return elements.get(id);
};
const context=vm.createContext({document:{getElementById:get},Intl});
vm.runInContext(fs.readFileSync(path.join(root,'herramientas/calculadoras.js'),'utf8'),context);
let cases=0;
function check(name,fn){try{fn();cases++;}catch(e){throw new Error(name+': '+e.message);}}
const call=(name,...args)=>context[name](...args);
check('cost normal',()=>assert.equal(call('costPerServing',7.2,4),1.8));
check('cost zero',()=>assert.equal(call('costPerServing',0,1),0));
check('cost max',()=>assert.equal(call('costPerServing',1e6,1),1e6));
check('cost max servings',()=>assert.equal(call('costPerServing',1e6,1e4),100));
for(const [total,servings] of [[-1,4],[1e6+1,4],[NaN,4],[Infinity,4],[1,0],[1,-1],[1,1.5],[1,1e4+1],[1,NaN],[1,Infinity],['1',4]])
  check('invalid cost '+total+'/'+servings,()=>assert.throws(()=>call('costPerServing',total,servings),/Datos no válidos/));
check('scale up',()=>assert.equal(call('scaleAmount',300,4,6),450));
check('scale down',()=>assert.equal(call('scaleAmount',300,6,2),100));
check('scale min',()=>assert.equal(call('scaleAmount',.01,1,1),.01));
check('scale max',()=>assert.equal(call('scaleAmount',1e6,1,1e4),1e10));
for(const args of [[0,1,1],[-1,1,1],[.001,1,1],[1e6+1,1,1],[NaN,1,1],[1,0,1],[1,1.5,1],[1,1,0],[1,1,1.5],[1,1,10001],[1,Infinity,1]])
  check('invalid scale '+args,()=>assert.throws(()=>call('scaleAmount',...args),/Datos no válidos/));
for(const [args,winner,a,b] of [[[2,500,3,1000],'B',4,3],[[3,1000,2,500],'A',3,4],[[1.5,500,3,1000],'=',3,3],[[0,100,0,100],'=',0,0],[[0,100,1,100],'A',0,10]])
  check('unit '+args,()=>{let r=call('unitCompare',...args);assert.equal(r.winner,winner);assert.equal(r.a,a);assert.equal(r.b,b);});
for(const args of [[-1,500,3,1000],[1,0,3,1000],[1,500,-1,1000],[1,500,3,0],[1,NaN,3,1000],[1,500,Infinity,1000],[1,1e6+1,3,1000],[1,500,3,.001]])
  check('invalid unit '+args,()=>assert.throws(()=>call('unitCompare',...args),/Datos no válidos/));
function submit(id,inputs){for(const [k,v] of Object.entries(inputs))get(k).valueAsNumber=v;let prevented=false;get(id).events.submit({preventDefault(){prevented=true;}});assert(prevented);}
check('UI cost',()=>{submit('coste',{total:7.2,raciones:4});assert.equal(get('out-coste').textContent,'1,80 € por ración');});
check('UI clears stale result',()=>{get('coste').events.input();assert.equal(get('out-coste').textContent,'');});
check('UI handles invalid submission',()=>{submit('coste',{total:1,raciones:0});assert.equal(get('out-coste').textContent,'Revisa los importes y cantidades.');});
check('UI scale',()=>{submit('ajuste',{cantidad:300,original:4,nueva:6});assert.equal(get('out-ajuste').textContent,'450,000 en la unidad original');});
check('UI unit kg',()=>{get('unidad').value='kg';submit('comparar',{'precio-a':2,'peso-a':500,'precio-b':3,'peso-b':1000});assert.match(get('out-comparar').textContent,/A: 4,0000 €\/kg · B: 3,0000 €\/kg.*Menor precio unitario: B/);});
check('UI unit litre tie',()=>{get('unidad').value='l';submit('comparar',{'precio-a':1.5,'peso-a':500,'precio-b':3,'peso-b':1000});assert.match(get('out-comparar').textContent,/Mismo precio unitario/);assert.match(get('out-comparar').textContent,/€\/l/);});
console.log('OK: '+cases+' cases; arithmetic, bounds, invalid data, formatting and simulated form events.');
