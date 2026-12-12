"""Transform the six audited Dev179 pages; stop on an unexpected source revision."""
from pathlib import Path
here=Path(__file__).resolve().parent

def page(orig,version='1.21-dev180'):
 s=orig.decode()
 def swap(a,b,n=1):
  nonlocal s
  if s.count(a)!=n:raise ValueError((s.count(a),n,a[:119]))
  s=s.replace(a,b)
 def between(start,end,b):
  a=s.index(start);stop=s.index(end,a+len(start));swap(s[a:stop],b)
 def part(name):return (here/name).read_text()
 swap('1.21-dev179',version,4)
 swap('function SS122_mount(){',part('choices.js')+'\nfunction SS122_mount(){')
 swap('<style id="ss174-choice-guard-style">',part('choices.css')+'\n<style id="ss174-choice-guard-style">')
 mark='<script id="ss174-choice-guard-script">'
 between(mark,'</script>',mark+'\n'+part('overlay.js'))
 # Event IDs should not collide after the head of a same-minute queue has been consumed.
 swap('const r=a.id??`${a.kind}:${W(e)}:${e.pending.length}`;if(e.pending.some(l=>l.id===r))return;',
 '''let r=a.id;
 if(r==null){let i=e.pending.length;const key=a.kind+':'+W(e)+':';do{r=key+i++}while(e.pending.some(l=>l.id===r))}
 else if(e.pending.some(l=>l.id===r))return;''')
 swap('e.pending=e.pending.filter(t=>t!==n);try{SSP_inNa','e.pending.shift();try{SSP_inNa')
 swap('const options=SS152_options(a),optionIds=', 'const options=SS180_options(e,a),optionIds=')
 between('  const a=e.pending.find(x=>x?.id===id);if(!a)return;\n  const opts=SS152_options(a);','  let running=SS152_dispatching.get(e);',"""  const a=e.pending[0];if(!a||a.id!==id)return;
  const row=SS180_options(e,a).find(o=>o.id===choice);
  if(!row||SS152_disabled(row)){SS152_error(e,a,row?.off||'현재 선택할 수 없는 항목입니다.');return;}
  if(a.ss91Error)delete a.ss91Error;
""")
 swap('function MDe(e,a,s){var r;return a.kind==="orb_ring"&&s.id==="take"?{...s,off:Hle(e,(r=a.data)==null?void 0:r.heroine)??void 0}:s}', 'function MDe(e,a,s){return SS180_resolve(e,a,s)}')
 # Both compact and regular views live immediately inside the main app.
 swap('d.jsx(SS172_SceneChoiceModal,{}),d.jsx(Pua,{}),d.jsx(voa,{})','d.jsx(voa,{})')
 swap('a!=="tutorial"&&d.jsx(Aua,{})','a!=="tutorial"&&d.jsxs(d.Fragment,{children:[d.jsx(Aua,{}),d.jsx(Pua,{}),d.jsx(SS172_SceneChoiceModal,{})]})')
 swap('ja(b.title),Se(k=>m8(k,b.id,"skip"))','SS180_pick(b,"skip")')
 swap('ja(r.title),Se(u=>m8(u,r.id,"skip"))','SS180_pick(r,"skip")')
 swap('onClick:()=>{ja(a.title);Se(g=>m8(g,a.id,\'confirm\'));Tua(a)}',"""disabled:!SS180_options(e,a).some(o=>o.id==='confirm'&&!SS152_disabled(o)),onClick:()=>SS180_pick(a,'confirm')""")
 swap('if(r.kind==="ss96-expedition-roster")return d.jsx(SS96_RosterModal', 'if(r.kind==="ss96-expedition-roster"&&SS180_options(t,r).some(o=>o.id==="confirm"&&!SS152_disabled(o)))return d.jsx(SS96_RosterModal')
 between('d.jsx("div",{className:"col",style:{gap:6},children:r.options.map(u=>','const Gye=e=>','d.jsx(SS180_Choices,{game:t,event:r})]})}')
 swap('l=i(e.title),o=r===e.id;return d.jsxs("div",{className:"box town-step"',"""l=i(e.title),o=r===e;
 if(o)return d.jsx('button',{className:'primary ss180-reopen','data-testid':'town-step-close',onClick:()=>n(null),children:'선택 대기 · '+l+' · 펼치기'});
 return d.jsx('div',{className:'modal-bg ss180-town','data-pending-modal':'1',role:'dialog','aria-modal':true,'aria-label':l,children:d.jsxs("div",{className:"box town-step" """)
 swap('onClick:()=>n(o?null:e.id),children:o?"펼치기 ▾":"닫기 ✕"', 'onClick:()=>n(e),children:"접기"')
 start='!o&&d.jsx("div",{className:"col",style:{gap:6},children:e.options.map(f=>'
 stop=']},f.id))})]})}'
 idx=s.index(start);target=s[idx:s.index(stop,idx)+len(stop)]
 swap(target,'d.jsx(SS180_Choices,{game:s,event:e,town:true})]})})}')
 # Visible and inline scene choices have the same guard, including stale controls.
 between(' const choices=scene?.kind==="auto"&&Array.isArray(scene.choices)',' const sig=choices.length',""" const choices=game?.pending?.length?[]:SS180_sceneRows(scene);
""")
 swap('title:c.hint||c.label||c.id,onClick:()=>{ja("장면 선택");Se(g=>Sce(g,c.id))}', 'disabled:!!c.off,title:c.off||c.hint||c.label||c.id,onClick:()=>SS180_scenePick(scene,c.id)')
 swap('c.hint?d.jsx("span",{className:"hint",children:c.hint}):null','(c.off||c.hint)?d.jsx("span",{className:"hint",children:c.off||c.hint}):null')
 swap('이 선택지는 장면 진행을 멈추는 필수 분기입니다. 선택하면 기존 장면 처리기로 그대로 이어집니다.','선택을 마칠 때까지 시간이 멈춥니다.')
 swap('children:t.choices.map(p=>d.jsx("button",','children:SS180_sceneRows(t).map(p=>d.jsx("button",')
 swap('title:p.hint,onClick:()=>{ja("장면 선택"),Se(x=>Sce(x,p.id))},children:p.label','disabled:!!p.off,title:p.off||p.hint,onClick:()=>SS180_scenePick(t,p.id),children:p.label')
 swap('if(!n||n.kind!=="auto"||!n.choices)return;const t=n.heroine,i=e.heroines[t];if(n.choices=void 0,','if(!SS180_sceneRows(n).some(c=>c.id===a&&!SS152_disabled(c)))return;const t=n.heroine,i=e.heroines[t];if(n.choices=void 0,')
 # Preserve the stored action, but recover auxiliary state absent in older saves.
 swap('PR=SSP_hx(e).prop[h];const yes=', 'PR=((SSP_hx(e).prop??={})[h]??={day:e.day});const yes=')
 swap('H.line.ok=1;hr.resignation=', '(H.line??={h,asked:e.day}).ok=1;hr.resignation=')
 swap('h=kh.list[r].find(g=>g.id===n);if(!h)return;', 'h=kh.list[r]?.find(g=>g.id===n);if(!h)return;')
 swap('Object.entries(r.leafCount).map(([i,l])=>`${Ca[i].label}×${l}`)', 'Object.entries(r.leafCount??{}).map(([i,l])=>`${Ca[i]?.label??i}×${l}`)')
 swap("raw:true,her:id,speaker:id,source:'aren-leave-offscreen'", "raw:false,her:id,speaker:id,source:'aren-leave-offscreen'")
 swap('q(e,`{name:aren}의 사장님 신뢰 ', 'q(e,`${e.names?.aren??"아렌"}의 사장님 신뢰 ')
 swap('k=b.locked?`${m.ladder?', 'k=b.gate??(b.locked?`${m.ladder?')
 swap('}${b.locked}`:null,y=m.habit?', '}${b.locked}`:null),y=m.habit?')
 swap('if(d?.v===1){if(d.day!==e.day){d.day=e.day;d.restocks=0;d.tidied=false;}return d;}if(!create)return null;',"""if(d?.v===1){
  if(d.day===e.day)return d;
  const today={day:e.day,restocks:0,tidied:false};
  if(Object.isFrozen(d))return {...d,...today};
  return Object.assign(d,today);
 }if(!create)return null;""")
 swap('if(s?.v===1){s.sessions??={};s.seq=Number(s.seq)||0;return s;}','if(s?.v===1){if(Object.isFrozen(s))return s;s.sessions??={};s.seq=Number(s.seq)||0;return s;}')
 # Use assigned rooms for the night menu and preserve native interaction gates.
 swap('for(const[a,s]of Object.entries(Nm))', 'for(const[a,s]of Object.entries(SS180_rooms(e)))')
 swap('function iYe(e,a){const s=Nm[a];','function iYe(e,a){const s=SS180_rooms(e)[a];')
 swap('e.player.location="corridor2";const r=s.map(t=>', 'e.player.location=je[a]?.floor===3?"corridor3":"corridor2";const r=s.map(t=>')
 swap('function zde(e,a,s){const r=Nm[a];if(!r)return"없는 방";', '''function zde(e,a,s){const r=SS180_rooms(e)[a];if(!r)return"없는 방";
 if(s&&(!r.includes(s)||e.heroines[s]?.location!==a))return "이미 자리를 떠났습니다";''')
 swap('const s=(Nm[a]??[]).filter(r=>e.heroines[r].location===a)', 'const s=(SS180_rooms(e)[a]??[]).filter(r=>e.heroines[r].location===a)')
 swap('title:"2인실",text:"두 침대. 누구 곁으로 갈까? 다른 한 사람은 따로 깰 수 있다."','title:ta(a,e.names),text:"누구 곁으로 갈까? 같은 방에 있는 사람도 깰 수 있다."')
 swap('Nm[a]&&Nm[a].some(c=>e.heroines[c].location===a)','SS180_rooms(e)[a]?.some(c=>e.heroines[c].location===a)')
 swap('t=["seren_risel_room"].includes(n)?["seren","risel"].find(o=>o!==a&&e.heroines[o].location===n):void 0', 't=SS180_rooms(e)[n]?.find(o=>o!==a&&e.heroines[o].location===n)')
 swap('vars:{mate:l?U.indexOf(l):-1,room:l?1:0}', 'vars:{mate:l?U.indexOf(l):-1,...(l?{mateActor180:l}:{}),room:l?1:0}')
 swap('const l=(r=a.vars)==null?void 0:r.mate;if(l!==void 0&&l>=0){const o=U[l],c=e.heroines[o];','const l=SS180_nightMate(e,a);if(l){const o=l,c=e.heroines[o];')
 swap('((s=a.vars)==null?void 0:s.mate)!==void 0&&a.vars.mate>=0?"룸메이트가 깰 수 있음"', 'SS180_nightMate(e,a)?"룸메이트가 깰 수 있음"')
 swap('(((a=t.vars)==null?void 0:a.mate)??-1)>=0&&d.jsxs("div"', 'SS180_nightMate(n,t)&&d.jsxs("div"')
 swap('U[t.vars.mate]','SS180_nightMate(n,t)',2)
 swap('const i=e.player.location==="corridor2"||Nm[e.player.location];','''const rooms180=SS180_rooms(e),i=e.player.location==="corridor2"||e.player.location==="corridor3"||rooms180[e.player.location],
 floor180=je[e.player.location]?.floor===3?3:2,above180=Object.keys(rooms180).some(id=>je[id]?.floor===3);''')
 swap('i&&Object.keys(Nm).map(l=>', '''i&&(floor180===3||above180)&&d.jsx("button",{className:"choice","data-testid":"night-switch-floor",disabled:!!e.scene||!!e.pending.length,onClick:()=>a("계단",g=>SS180_nightStairs(g,floor180===3?2:3)),children:floor180===3?"2층으로 (계단 발소리 판정)":"3층으로 (계단 발소리 판정)"}),
 i&&Object.keys(rooms180).filter(id=>(je[id]?.floor===3?3:2)===floor180).map(l=>''')
 swap('className:"choice",disabled:!!e.scene,onClick:()=>a("엿듣기",','className:"choice","data-testid":"night-check-"+l,disabled:!!e.scene||!!e.pending.length,onClick:()=>a("엿듣기",')
 swap('className:"choice",disabled:!!e.scene||e.locks[l]==="bolted"','className:"choice","data-testid":"night-open-"+l,disabled:!!e.scene||!!e.pending.length||e.locks[l]==="bolted"')
 swap('u&&t$(e,i.heroine,{band:u,guest:i.partner,place:i.place})}', '''u&&t$(e,i.heroine,{band:u,guest:i.partner,place:i.place});
 if(o&&e.night?.walking&&e.player.location===i.place&&SS180_rooms(e)[i.place])e.player.location=je[i.place]?.floor===3?'corridor3':'corridor2';
 }''')
 swap('function tYe(e){if(!e.night.walking)', 'function tYe(e){const down180=je[e.player.location]?.floor===3;if(!e.night.walking)')
 swap('q(e,ce(e,["act.night.stairs"],void 0,', 'q(e,down180?"계단을 내려와 2층 복도에 섰다.":ce(e,["act.night.stairs"],void 0,')
 return s.encode()
