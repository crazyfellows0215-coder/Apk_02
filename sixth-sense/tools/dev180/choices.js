/* SS180: render, dispatch and action metadata use the same current options. */
function SS180_reason(o) {
 if(!SS152_disabled(o))return null;
 return [o.off,o.reason,o.disabledReason,o.why,o.hint].find(v=>typeof v==='string'&&v.trim())||'현재 선택할 수 없습니다';
}
function SS180_handler(a){
 return SS152_own(Na,a.kind)&&typeof Na[a.kind]==='function';
}
function SS180_price(e,a,o){
 if(a.kind==='fac_hush'&&o.id==='pay')return 100;
 if(a.kind==='ssp_hrgift')return o.id==='wine'?20:o.id==='tea'?10:0;
 if(a.kind==='bu_trouble'&&o.id==='help')return kh.list[a.data?.heroine]?.find(g=>g.id===a.data?.id)?.cost??0;
 if(a.kind==='town_step'&&o.id==='go'&&a.data?.step===0)return cu[a.data.ev]?.cost??0;
 return 0;
}
function SS180_resolve(e,a,o){
 const label=String(o.label??'').trim()?String(o.label):String(o.id);
 let row={...o,label};
 if(a.kind==='orb_ring'&&o.id==='take'){
  try{row.off=Hle(e,a.data?.heroine)??undefined}catch(_){row.off='현재 연결할 수 없습니다'}
 }
 let why=SS180_reason(row);
 if(!SS180_handler(a))why='이 버전에서 지원하지 않는 사건입니다';
 if(a.kind==='night_target'){
  const room=a.data?.room;
  if(!SS180_rooms(e)[room]?.includes(o.id)||e.heroines[o.id]?.location!==room)why='이미 자리를 떠났습니다';
  else if(e.locks?.[room]==='bolted')why='안쪽 빗장이 걸려 있습니다';
 }
 if(a.kind==='town_step'){
  const ev=e.p6?.outing?.ev,def=ev&&cu[ev.id];
  if(!ev||!def?.steps?.[ev.step]||ev.id!==a.data?.ev||ev.step!==a.data?.step)why='이미 종료되거나 변경된 나들이입니다';
 }
 if(a.kind==='ss96-expedition-roster'&&a.data?.week!==Kn(e.day))why='원정 편성 시점이 지났습니다';
 if(a.kind==='aftermath'&&o.id!=='skip'&&o.id!=='ignore'&&(!SS152_own(RY,o.id)||!foe.some(x=>x.id===o.id)))why='이전 버전의 선택 항목입니다';
 if(a.kind==='ssp_encg'&&!SS152_own(pR,a.data?.id))why='손님 요청 정보를 확인할 수 없습니다';
 const cost=SS180_price(e,a,o);
 if(cost>0){
  if(a.kind==='town_step')row.label+=' · '+cost+'G';
  if(e.inn.gold<cost)why=cost+'G 필요 · 보유 '+e.inn.gold+'G';
 }
 if(a.kind==='interaction_event'){
  const ctx=a.data?.interaction;
  if(ctx?.route==='relationship119'){
   const s=SS119_session(e,a.data?.sessionRoute??'inn');
   if(!s||s.token!==a.data?.token||s.h!==(a.data?.heroine??ctx.actor))why='이미 종료된 사건입니다';
   else if((o.id==='knock'&&s.scene150?.door?.knocked)||(o.id==='listen'&&s.scene150?.door?.listened))why='이미 선택한 행동입니다';
  }else if(ctx?.route==='barn160'){
   const farm=SSP_byfR(e),session=farm&&SS160_findSession(farm,a.data?.token??ctx.token);
   const job=session&&SS164_job(e,farm,session);
   if(!session?.active||!job||job.interactionToken160!==session.token||!SS160_isSexJob(job))why='이미 종료된 사건입니다';
  }else{
   const key=ctx?.delegateKind??ctx?.originKind;
   if(!key||key===a.kind||!SS180_handler({kind:key}))why='이 버전에서 지원하지 않는 상호작용입니다';
  }
 }
 return {...row,off:why||undefined};
}
function SS180_unique(list){
 const rows=new Map();
 for(const o of list){
  const old=rows.get(o.id);
  if(!old)rows.set(o.id,o);
  else if(SS180_reason(o))rows.set(o.id,{...old,off:SS180_reason(o)});
 }
 return [...rows.values()];
}
function SS180_options(e,a){
 return SS180_unique(SS152_options(a).map(o=>SS180_resolve(e,a,o)));
}
function SS180_pick(event,id){
 const state=A.getState(),e=state.game;
 if(!e||e.pending?.[0]!==event||state.ui.modal==='recollections')return;
 const selected=SS180_options(e,event).find(o=>o.id===id);
 if(!selected||SS152_disabled(selected))return;
 try{
  ja(event.title||'사건 선택');
  Se(g=>m8(g,event.id,id));
  Tua(event);
 }catch(error){
  console.error('[선택지] 사건 처리 실패',event.kind,error);
  A.getState().act(g=>{
   const a=g.pending?.[0];if(a?.id!==event.id)return;
   SS152_error(g,a,'처리하지 못했습니다. 다시 선택하거나 되돌리기를 눌러 주세요.');
  });
 }
}
function SS180_Recovery({event}){
 const [confirm,setConfirm]=B.useState(null);
 const cleanup=()=>{
  const e=A.getState().game;
  if(e?.pending?.[0]!==event||SS180_options(e,event).some(o=>!SS152_disabled(o)))return;
  if(confirm!==event){setConfirm(event);return}
  ja('진행할 수 없는 사건 닫기');
  Se(g=>{
   const a=g.pending?.[0];
   if(!a||a.id!==event.id||SS180_options(g,a).some(o=>!SS152_disabled(o)))return;
   const town=g.p6?.outing?.ev;
   g.pending.shift();
   if(a.kind==='town_step'&&town&&cu[town.id]?.steps?.[town.step]){
    KB(g);return;
   }
   if(a.kind==='ss96-expedition-roster'&&a.data?.week===Kn(g.day)){
    Wa(g,SS96_event(g));return;
   }
   q(g,'선택할 수 없는 사건을 결과 없이 닫았습니다.',{kind:'notice',raw:true});
  });
 };
 const redo=event.kind==='town_step'||event.kind==='ss96-expedition-roster';
 return d.jsxs('div',{className:'ss180-recovery',role:'alert',children:[
  d.jsx('div',{children:confirm===event?'계속하면 이 선택창의 결과와 보상은 적용되지 않습니다.':'현재 선택할 수 있는 항목이 없습니다. 이전 행동을 되돌리거나 이 사건을 정리할 수 있습니다.'}),
  d.jsx('button',{type:'button','data-testid':'ss180-recover',onClick:cleanup,children:confirm===event?'확인':redo?'선택창 다시 확인':'이 사건만 닫기'}),
  confirm===event&&d.jsx('button',{type:'button',onClick:()=>setConfirm(null),children:'취소'})
 ]});
}
function SS180_Choices({game,event,town=false}){
 const options=SS180_options(game,event),actor=event.data?.heroine??(town?game.p6?.outing?.heroine:null);
 const display=v=>typeof v==='string'?Br(v,game.names,{her:actor}):'';
 return d.jsxs('div',{className:'col ss180-options',children:[
  options.map(o=>{
   const label=display(o.label),off=display(o.off),hint=off||display(o.hint),tip=off||display(o.tip)||hint;
   return d.jsxs('button',{type:'button',className:'primary choice pc-opt',
    'data-hk-source':town?'hk-4fcad7ffbf86eaabeffa':'hk-dca5ecd47f16033f6704',
    'data-testid':(town?'town-step-':'pending-option-')+o.id,disabled:!!o.off,
    title:tip?label+' — '+tip:undefined,onClick:()=>SS180_pick(event,o.id),
    children:[label,hint&&d.jsx('span',{className:'muted ss180-hint',children:(off?'잠김 · ':'')+hint})]
   },typeof o.id+':'+o.id);
  }),
  !options.some(o=>!SS152_disabled(o))&&d.jsx(SS180_Recovery,{event})
 ]});
}
function SS180_sceneRows(scene){
 if(scene?.kind!=='auto'||!Array.isArray(scene.choices))return [];
 const rows=SS180_unique(scene.choices.filter(c=>c&&typeof c.id==='string'&&(
  ['continue','next','stop','leave','myroom','quiet','pretend_go'].includes(c.id)||
  (c.id.startsWith('finish_')&&Gf.some(x=>x.id===c.id.slice(7)))
 )).map(c=>({...c,off:SS180_reason(c)||undefined})));
 if(!rows.some(c=>!SS152_disabled(c))&&!rows.some(c=>c.id==='stop')){
  rows.push({id:'stop',label:'장면 마치기',hint:'진행할 수 있는 선택지가 없어 이 장면을 마칩니다.'});
 }
 return rows;
}
function SS180_scenePick(scene,choice){
 const state=A.getState();
 if(state.game?.scene!==scene||state.game.pending?.length||state.ui.modal==='recollections')return;
 if(!SS180_sceneRows(scene).some(c=>c.id===choice&&!SS152_disabled(c)))return;
 try{ja('장면 선택');Se(g=>Sce(g,choice))}
 catch(error){console.error('[장면] 선택 실패',error);ke('선택을 적용하지 못했습니다. 다시 선택하거나 되돌리기를 눌러 주세요.')}
}
// Room assignment comes from the save. Never add staff IDs to the global cast list.
function SS180_rooms(e){
 const rooms=Object.create(null);
 for(const [room,ids] of Object.entries(Nm)){
  const current=ids.filter(id=>SS68_live(e,id));
  if(current.length)rooms[room]=current;
 }
 for(const job of SS26_staff(e)){
  const room=SS83_home(e,job);
  if(!room||!je[room]||!SS68_live(e,job.id))continue;
  const ids=rooms[room]??(rooms[room]=[]);
  if(!ids.includes(job.id))ids.push(job.id);
 }
 return rooms;
}
function SS180_nightMate(e,scene){
 const actor=scene?.vars?.mateActor180??U[scene?.vars?.mate];
 return actor&&SS68_live(e,actor)&&actor!==scene.heroine&&e.heroines[actor].location===scene.place?actor:null;
}
function SS180_nightStairs(e,floor){
 if(!e.night?.walking||e.scene||e.pending.length)return '현재 이동할 수 없습니다';
 if(floor===2)return tYe(e);
 if(floor!==3||!Object.keys(SS180_rooms(e)).some(id=>je[id].floor===3))return '현재 이용할 숙소가 없습니다';
 const from=e.player.location;
 if(je[from]?.floor!==2)return '2층 계단에서 이동할 수 있습니다';
 const volume=e.player.style==='careful'?3:e.player.style==='bold'?5:4;
 e.player.location='corridor3';
 Pa.emit('sfx',{event:'move.footsteps',place:'corridor3'});
 const heard=Ox(e,'corridor3',volume)&&na(e,.4);
 q(e,heard?'계단이 삐걱 울렸다. 아래층에서 뒤척이는 소리가 들린다.':'계단을 올라 3층 복도에 섰다.',{kind:heard?'risk':'chore'});
 if(heard)aa(e,3,'한밤의 발소리');
 return 'ok';
}
