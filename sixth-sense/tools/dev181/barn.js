/* Barn prompts. Behavior templates must never determine a second subject's appearance. */
function SS181_path(f){
 const p=typeof f?.key==='string'&&f.key.split('|').find(x=>x.startsWith('event.byf.'));
 return p?p.split('.').slice(2):[];
}
function SS181_profile(e,m){
 return !!m?.species && !!(SS159_speciesRow(e,m.species)||Object.hasOwn(SS149_SPECIES,m.species)||SS160_instancePrompt(m));
}
function SS181_room(e,h,m){
 const job=SS149_jobForActor(SSP_byfR(e),h);
 const room=[job?.room,m&&SSP_byfRoomId(m),e.heroines?.[h]?.location].find(x=>x&&SSP_byfIsRoom(x));
 return room||SSP_BYF_ROOMS[0];
}
// Resolve participants from the actual job, never from whoever is currently watching.
function SS181_capture(e,f,list){
 if(!f)return f;
 const subjects=[];
 for(const m of list){
  if(!SS181_profile(e,m)||subjects.some(x=>x.speciesId===m.species))continue;
  const who=SS160_partner(e,SSP_byfR(e),null,m);
  const entry={speciesId:m.species,entityId:m.id};
  if(['custom-instance','saved-instance'].includes(who?.appearanceSource)){
   entry.appearancePrompt=who.appearancePrompt;
   entry.appearanceSource=who.appearanceSource;
  }
  subjects.push(entry);
 }
 if(subjects.length){
  f.barn181={subjects};
  // Store the same corrected auto tags in new snapshots and in the scene editor.
  if(SS181_path(f)[0]==='care'&&!f.easygen.some(x=>x.includes('{{ssappearance159:species:'))){
   const {sources}=SS159_nativeSlots(f,f,e);
   Object.assign(f,SS181_frame(f,sources,e));
  }
 }
 return SS_staffCaptureImageFrame(e,f);
}
function SS181_sources(result,f,game){
 const path=SS181_path(f);if(!path.length)return result;
 const e=result.e??game,partners=new Map();
 const explicit=f.barn181?.subjects??[];
 for(const p of [...explicit,f.livestock160?.partner])if(p?.speciesId)partners.set(p.speciesId,p);
 for(const id of path){
  if(!Object.hasOwn(SS149_SPECIES,id)&&!SS159_speciesRow(e,id))continue;
  if(!partners.has(id))partners.set(id,{speciesId:id});
 }
 for(const [id,p] of partners){
  const key='species:'+id,row=SS159_speciesRow(e,id),info=SS149_SPECIES[id];
  const custom=SS160_text(p.appearancePrompt);
  const individual=custom&&(p.appearanceSource==='custom-instance'||(p.appearanceSource==='saved-instance'&&!SS159_text(row?.prompt)));
  if(!row&&!info&&!individual)continue;
  if(!row&&id.startsWith('ww_species_')&&!individual)continue;
  let src=SS159_speciesIdentity(e,id,row);
  if(individual)src={...src,prompt:custom,instance160:true,custom:true};
  if(src.prompt)result.sources.set(key,src);
 }
 return result;
}
function SS181_group(source){
 const humanoid=SS149_SPECIES[source.id]?.base==='humanoid';
 const generic=source.custom||source.managed;
 const first=SSP_bare(SSP_byfTags(source.prompt)[0]??'');
 const species=!generic&&/^[a-z][a-z -]{0,48}$/i.test(first)?first:'';
 return {humanoid:!generic&&humanoid,generic,
  label:species?'The '+species:'The other subject'};
}
function SS181_care(e,id,action){
 const humanoid=SS149_SPECIES[id]?.base==='humanoid'&&!SS159_speciesRow(e,id);
 const simple={check:'checking physical condition',approach:'approaching slowly, open palm',
  head:'gently patting the head',back:'checking the back',side:'brushing dust off the shoulder',
  feed:'offering a bowl of food',tame:'training with hand signals'};
 if(humanoid&&Object.hasOwn(simple,action))return simple[action];
 return SS159_CARE[action]??SS159_CARE.wait;
}
function SS181_camera(m,act){
 const id=act.slot==='astride'?'riding':act.id;
 const pose=SSP_BYF_P.actPose?.[id];
 let chosen=typeof pose==='string'||Array.isArray(pose)?pose:pose?.[m.species]??pose?._;
 if(Array.isArray(chosen))chosen=chosen[((Number(act.vi)||0)%chosen.length+chosen.length)%chosen.length];
 return SSP_byfTags(chosen).filter(t=>SS159_CAMERA.test(SSP_bare(t)));
}
function SS181_tags(tags){
 const out=[],seen=new Set();
 for(const token of tags){
  for(const part of SSP_byfTags(token)){
   const t=part.replace(/^\\\(([^()]+)\\\)$/,'($1)'),key=SSP_bare(t);
   if(!key||seen.has(key))continue;
   seen.add(key);out.push(t);
  }
 }
 return out;
}
function SS181_details(f,sources){
 const path=SS181_path(f),used=[...sources.values()].filter(x=>x.kind==='species');
 if(!path.length||!used.length)return null;
 const care=path[0]==='care',walk=path[0]==='walk',action=care?path.at(-1):path[path.indexOf(used[0].id)+1];
 return {path,used,care,walk,action};
}
// Rebuild computed tags on saved frames too. Do not mutate frozen frames or scene edits.
function SS181_frame(f,sources,e){
 const d=SS181_details(f,sources);
 if(!d)return SS159_removeLegacySpeciesTags(f,sources);
 const {path,used,care,walk,action}=d,P=SSP_BYF_P;
 const old=used.filter(x=>!(f.easygen??[]).some(t=>t.includes(SS159_identitySlot(x))));
 const removed=new Set(),extra=[];
 const drop=val=>{
  if(typeof val==='string'){
   for(const tag of SSP_byfTags(val))if(!SS159_CAMERA.test(SSP_bare(tag)))removed.add(SSP_bare(tag));
  }else if(val&&typeof val==='object')Object.values(val).forEach(drop);
 };
 for(const src of old){
  const id=src.id;
  if(care){
   drop(P.care?.[id]?.[action]??P.care?.wait);
   if(action!=='clean')extra.push(SS181_care(e,id,action));
  }else{
   drop(P.actPose?.[action]);drop(P.limb?.[id]);drop(P.nohead?.[id]);drop(P.bestiality);
   if(P.actPose?.[action])extra.push(SS159_BARN_ACTION[action]??action.replaceAll('_',' '));
   if(path.includes('fin'))extra.push('activity just finished');
  }
 }
 const easygen=[...(f.easygen??[])];
 for(const src of old)easygen.push(SS159_identitySlot(src));
 const joined=f.livestock160?.observerMode==='join'||f.scene?.includes('{{appearance:innkeeper}}');
 const custom=used.some(x=>SS181_group(x).generic);
 const male=used.filter(x=>SS181_group(x).humanoid).length+Number(!!joined);
 const others=used.length+Number(!!joined)-male;
 const counts=custom?[joined?'three distinct subjects':used.length===1?'two distinct subjects':'multiple distinct subjects']:
  ['1girl',male===1?'1boy':male>1?male+'boys':'',others?others+'other':''].filter(Boolean);
 const nativeLabels=new Set(used.flatMap(x=>[SSP_BYF_BLAB[x.id]??'The beast',SS181_group(x).label]));
 const keep=tag=>{
  if(typeof tag!=='string')return false;
  if(tag.startsWith('[')&&nativeLabels.has(tag.slice(1,tag.indexOf(':'))))return false;
  if(/^(?:solo|\d+(?:girls?|boys?|others?)|(?:two|three|multiple) distinct subjects)$/i.test(tag))return false;
  if((walk||custom)&&tag==='damp fur')return false;
  return !removed.has(SSP_bare(tag));
 };
 const clean=tags=>(tags??[]).filter(keep).flatMap(t=>{
  if(t.includes(',')&&/\\\(|barn interior|wooden stalls|motion blur|outdoors/.test(t))return SS181_tags([t]);
  return [t];
 });
 const scene=[...counts,...clean(f.scene),...SS181_tags(extra)];
 const prose=(f.prose??[]).filter(t=>![SSP_BYF_OWN,SSP_BYF_ORAL,SSP_BYF_HAND,SSP_ORAL_MAN].includes(t));
 return {...f,easygen,scene,prose,modifiers:(f.modifiers??[]).map(m=>({...m,tags:clean(m.tags)}))};
}
// Keep the actor's wardrobe with the actor. A named block survives both prompt converters.
function SS181_template(result,context){
 const {sources,frame}=context,d=SS181_details(frame,sources);
 if(!d)return SS159_storySpeciesTemplate(result.prompt,sources).prompt;
 let text=result.prompt;
 const tail=[];
 for(const source of d.used){
  const slot=SS159_identitySlot(source);
  if(!text.includes(slot))continue;
  const g=SS181_group(source);
  text=text.replaceAll(slot,'').replace(/,\s*(?=,|$)/g,'').trim();
  if(result.edited){
   // Existing image edits own their text. Only replace the exact fragments copied from defaults.
   const label=SSP_BYF_BLAB[source.id]??'The beast';
   const before='['+label+': ';
   const at=text.indexOf(before);
   if(at>=0){
    const end=text.indexOf(']',at+before.length);
    if(end>=0){
     const inner=text.slice(at+before.length,end);
     if(inner===source.prompt)text=text.slice(0,at)+slot+text.slice(end+1);
     else continue;
    }
   }
   if(!text.includes(slot)&&text.includes(source.prompt))continue;
   if(d.care&&!g.generic&&text.includes(slot)){
    const tags=SSP_byfTags(SSP_BYF_P.care?.[source.id]?.[d.action]);
    const original=new Set(tags);
    // Some legacy edits collapsed the end of the stock grooming sentence into its first
    // clause. Require an unchanged species block AND an exact combination of stock words.
    const stem=label.toLowerCase()+"'s ";
    const start=tags[0]?.indexOf(stem)??-1;
    if(g.humanoid&&start>=0){
     const prefix=tags[0].slice(0,start+stem.length);
     for(const part of tags.slice(1))if(/^(?:feathered legs|forelock|mane)$/.test(part))original.add(prefix+part);
    }
    let replaced=false;
    const parts=text.split(/,\s*/).map(t=>{
     if(!original.has(t))return t;
     if(replaced)return '';
     replaced=true;return SS181_care(null,source.id,d.action);
    });
    text=parts.filter(Boolean).join(', ');
   }
  }
  if(!text.includes(slot))tail.push(slot);
  sources.set('species:'+source.id,{...source,prompt:'['+g.label+': '+source.prompt+']',custom:true});
 }
 if(!tail.length)return text;
 const at=text.search(/(?:,\s*)?\{\{rating:|[.]\s+[A-Z]/);
 const before=(at<0?text:text.slice(0,at)).trim().replace(/,\s*$/,'');
 return [before,...tail].filter(Boolean).join(', ')+(at<0?'':text.slice(at));
}
// Only touch game-generated frame tags. User prompts are still protected slots at this point.
function SS181_stock(f){
 const path=SS181_path(f);
 if(!path.length)return f;
 const stock=path.find(x=>SS159_BASE_TYPES.includes(x));
 const active=stock||path.some(x=>Object.hasOwn(SS149_SPECIES,x)||x.startsWith('ww_species_'));
 if(!active)return f;
 const hasOwner=f.livestock160?.observerMode==='join'||[...f.easygen??[],...f.scene??[]].some(t=>/\{\{appearance:innkeeper\b/.test(t));
 const easygen=hasOwner?f.easygen:f.easygen?.filter(t=>!/^\{\{sspsz:\d+\}\}$/.test(t));
 if(!stock)return {...f,easygen};
 const feet=SSP_BYF_P.limb?.[stock]??'';
 const paws=/\bpaws?\b/i.test(feet),hooves=/\bhooves\b/i.test(feet);
 const scene=f.scene.filter(t=>{
  if(typeof t!=='string'||t.startsWith('['))return true;
  if(!paws&&/\b(?:paws?|canine|wolf|furred)\b/i.test(t))return false;
  if(!hooves&&/\b(?:hooves|hoof|stallion)\b/i.test(t))return false;
  return true;
 });
 const prose=(f.prose??[]).map(t=>t===SSP_BYF_OWN?'The animal and the handler have distinct appearances. Each keeps its own physical traits.':t);
 return {...f,scene,easygen,prose};
}
