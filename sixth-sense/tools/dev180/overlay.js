(()=>{
 if(window.__SS174_CHOICE_GUARD)return;
 window.__SS174_CHOICE_GUARD=1;
 // A real pointer event belongs to its target. Never send a synthetic click through another window.
 const sel='button.choice,button[data-testid^="ss53-action-"]';
 const redraw=()=>{
  for(const b of document.querySelectorAll(sel)){
   const old=b.querySelector(':scope > .ss174-lock-reason');
   const reason=b.disabled&&!b.classList.contains('pc-opt')?(b.title||'').trim():'';
   const label=[...b.childNodes].filter(c=>c!==old).map(c=>c.textContent).join('').trim();
   if(!reason||label===reason||label.includes(reason)){old?.remove();continue}
   const line='잠김 · '+reason;
   if(old?.textContent===line)continue;
   const el=old||document.createElement('span');
   el.className='ss174-lock-reason';el.textContent=line;
   if(!old)b.append(el);
  }
 };
 let queued=false;
 const update=()=>{if(!queued){queued=true;requestAnimationFrame(()=>{queued=false;redraw()})}};
 new MutationObserver(update).observe(document.documentElement,{subtree:true,childList:true,attributes:true,attributeFilter:['disabled','title']});
 update();
})();
