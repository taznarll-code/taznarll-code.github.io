"use strict";
const fmt=(n,d=2)=>new Intl.NumberFormat("es-ES",{maximumFractionDigits:d,minimumFractionDigits:d}).format(n);
function valid(n,min,max,integer=false){return Number.isFinite(n)&&n>=min&&n<=max&&(!integer||Number.isInteger(n));}
function costPerServing(total,servings){if(!valid(total,0,1e6)||!valid(servings,1,1e4,true))throw new Error("Datos no válidos.");return total/servings;}
function scaleAmount(amount,from,to){if(!valid(amount,.01,1e6)||!valid(from,1,1e4,true)||!valid(to,1,1e4,true))throw new Error("Datos no válidos.");return amount*to/from;}
function unitCompare(pa,qa,pb,qb){if(!valid(pa,0,1e6)||!valid(pb,0,1e6)||!valid(qa,.01,1e6)||!valid(qb,.01,1e6))throw new Error("Datos no válidos.");const a=1000*pa/qa,b=1000*pb/qb;return {a,b,winner:Math.abs(a-b)<0.000001?"=":a<b?"A":"B"};}
const value=id=>document.getElementById(id).valueAsNumber;
function bind(form,out,compute){const f=document.getElementById(form),o=document.getElementById(out);f.addEventListener("input",()=>{o.textContent="";});f.addEventListener("submit",e=>{e.preventDefault();try{o.textContent=compute();}catch{o.textContent="Revisa los importes y cantidades."}});}
bind("coste","out-coste",()=>fmt(costPerServing(value("total"),value("raciones")))+" € por ración");
bind("ajuste","out-ajuste",()=>fmt(scaleAmount(value("cantidad"),value("original"),value("nueva")),3)+" en la unidad original");
bind("comparar","out-comparar",()=>{const r=unitCompare(value("precio-a"),value("peso-a"),value("precio-b"),value("peso-b"));const u=document.getElementById("unidad").value;return "A: "+fmt(r.a,4)+" €/"+u+" · B: "+fmt(r.b,4)+" €/"+u+". "+(r.winner==="="?"Mismo precio unitario.":"Menor precio unitario: "+r.winner+".");});
