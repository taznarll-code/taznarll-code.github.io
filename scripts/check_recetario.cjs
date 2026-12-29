// Run with Node.js. Uses a simulated DOM, not a visual browser.
const assert=require("node:assert/strict");
const fs=require("node:fs");
const path=require("node:path");
const vm=require("node:vm");
const root=path.resolve(__dirname,"..");
const html=fs.readFileSync(path.join(root,"recetas/index.html"),"utf8");
const cards=[...html.matchAll(/<section class="panel recipe-card" data-course="([^"]+)" data-ingredients="([^"]+)">([\s\S]*?)<\/section>/g)].map(([,course,ingredients,body])=>({dataset:{course,ingredients},textContent:body.replace(/<[^>]+>/g," "),hidden:false}));
assert.equal(cards.length,6);
const events={};
const els={"#recipe-filter":{hidden:true,addEventListener:(event,fn)=>events[event]=fn},"#recipe-search":{value:""},"#recipe-course":{value:""},"#recipe-results":{hidden:true,textContent:""},"#recipe-empty":{hidden:true}};
vm.runInNewContext(fs.readFileSync(path.join(root,"recetas/recetario.js"),"utf8"),{document:{querySelector:s=>els[s],querySelectorAll:s=>cards},setTimeout:f=>f()});
function visible(){return cards.filter(c=>!c.hidden);}
function search(q,course=""){els["#recipe-search"].value=q;els["#recipe-course"].value=course;events.input();}
assert.equal(visible().length,6);
assert.equal(els["#recipe-filter"].hidden,false);
search("TREMPO");assert.equal(visible().length,1);assert.match(visible()[0].textContent,/Trempó/);
search("tomate calabacín");assert(visible().length>0);assert(visible().every(c=>/tomate/i.test(c.dataset.ingredients)&&/calabacín/i.test(c.dataset.ingredients)));
search("","principal");assert.equal(visible().length,3);
search("","acompanamiento");assert.equal(visible().length,3);
search("lentejas","acompanamiento");assert.equal(visible().length,0);assert.equal(els["#recipe-empty"].hidden,false);
assert.equal(els["#recipe-results"].textContent,"0 recetas");
search("   ");assert.equal(visible().length,6);assert.equal(els["#recipe-empty"].hidden,true);
search("trempó");assert.equal(els["#recipe-results"].textContent,"1 receta");
els["#recipe-search"].value="";els["#recipe-course"].value="";events.reset();assert.equal(visible().length,6);
let prevented=false;events.submit({preventDefault:()=>{prevented=true}});assert(prevented);
console.log("OK: 17 assertions (search, accents, ingredients, categories, empty state, reset and submit).");
