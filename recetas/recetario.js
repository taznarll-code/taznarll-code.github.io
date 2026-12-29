"use strict";
(() => {
  const form=document.querySelector("#recipe-filter");
  if(!form) return;
  const search=document.querySelector("#recipe-search");
  const course=document.querySelector("#recipe-course");
  const cards=[...document.querySelectorAll(".recipe-card")];
  const status=document.querySelector("#recipe-results");
  const empty=document.querySelector("#recipe-empty");
  const normalize=s=>s.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().trim();
  function filter(){
    const terms=normalize(search.value).split(/\s+/).filter(Boolean);
    let count=0;
    for(const card of cards){
      const haystack=normalize(card.textContent+" "+card.dataset.ingredients);
      const show=terms.every(term=>haystack.includes(term))&&(!course.value||card.dataset.course===course.value);
      card.hidden=!show;
      if(show) count++;
    }
    status.textContent=count===1?"1 receta":count+" recetas";
    empty.hidden=count!==0;
  }
  form.addEventListener("input",filter);
  form.addEventListener("change",filter);
  form.addEventListener("submit",event=>{event.preventDefault();filter();});
  form.addEventListener("reset",()=>setTimeout(filter,0));
  form.hidden=false;status.hidden=false;filter();
})();
