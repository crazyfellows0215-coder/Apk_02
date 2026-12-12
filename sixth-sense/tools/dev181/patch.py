"""Narrow barn prompt changes against the six verified Dev180 runtime views."""
from pathlib import Path
here=Path(__file__).resolve().parent

def page(orig,version='1.21-dev181'):
 s=orig.decode()
 def swap(a,b,n=1):
  nonlocal s
  if s.count(a)!=n:raise ValueError((s.count(a),n,a[:119]))
  s=s.replace(a,b)
 def between(start,end,b):
  a=s.index(start);stop=s.index(end,a+len(start));swap(s[a:stop],b)
 swap('1.21-dev180',version,4)
 swap('function SS159_barnRoom(e,h,m) {',(here/'barn.js').read_text()+'\nfunction SS159_barnRoom(e,h,m) {')
 between('function SS159_barnRoom(e,h,m) {','function SS159_barnFrame(','''function SS159_barnRoom(e,h,m) {
 return SS181_room(e,h,m);
}
''')
 swap('const room=(job&&typeof SS149_jobRoom===\'function\'?SS149_jobRoom(job):null)||(m&&typeof SSP_byfRoomId===\'function\'?SSP_byfRoomId(m):null)||e?.heroines?.[job?.h]?.location||null;',"""const room=job?.room||(m&&SSP_byfRoomId(m))||e?.heroines?.[job?.h]?.location||null;""")
 swap('SSP_byfIsRoom(e.player.location)?e.player.location:(SSP_byfR(e)&&SSP_byfR(e).job&&SSP_byfR(e).job.room)||"byf_barn1"', 'SS181_room(e,h,m)')
 swap('Hs(e,"event",f,title||"축사",{her:h,present:e.player.location===EO', 'SS181_capture(e,f,m?[m]:[]);Hs(e,"event",f,title||"축사",{her:h,present:e.player.location===EO')
 swap('const f = Is(e,h,\'byf.\'+key,[\'medium wide shot\',...scene,...state,...stages],\'none\',room,[],',"""const tags=SS181_tags(['medium wide shot',...scene,...state,...stages]);
 if(scene.includes(SSP_BYF_P.room)&&!tags.includes('indoors'))tags.push('indoors');
 const f = Is(e,h,'byf.'+key,tags,'none',room,[],""")
 swap('f.easygen.push(SS159_identitySlot(SS159_speciesIdentity(e,id)));\n }\n return SS_staffCaptureImageFrame(e,f);','f.easygen.push(SS159_identitySlot(SS159_speciesIdentity(e,id)));\n }\n return SS181_capture(e,f,monsters);')
 # Preserve the native edit keys for the original and expansion care frames.
 swap("const custom = monsters.filter(x=>SS159_speciesRow(e,x.species));","const custom = monsters.filter(x=>SS159_speciesRow(e,x.species)||SS160_instancePrompt(x));")
 swap('SS159_CARE[action]??SS159_CARE.wait,SSP_BYF_P.room','SS181_care(e,custom[0].species,action),SSP_BYF_P.room')
 swap('if (!SS159_speciesRow(e,m?.species)) return SS159_barnActionBase(e,h,m,act,phase);','if (!SS181_profile(e,m)) return SS159_barnActionBase(e,h,m,act,phase);')
 between(" const P = SSP_BYF_P, pose = P.actPose?.[act.id]",' const scene = [P.room,P.motion,',""" const P = SSP_BYF_P, camera=SS181_camera(m,act);
""")
 swap('if (!SS159_speciesRow(e,m?.species) || !w) return SS159_barnWalkBase(e,h,m,w,phase);','if (!SS181_profile(e,m) || !w) return SS159_barnWalkBase(e,h,m,w,phase);')
 swap(" const restored = SS159_storySpeciesTemplate(result.prompt,sources);\n const template = restored.prompt;"," const template = SS181_template(result,context);")
 swap('frame = SS159_removeLegacySpeciesTags(frame,sources);','frame = SS181_frame(frame,sources,e);')
 between(' const result=SS160_nativeSlotsBase(frame,origin,game),p=frame?.livestock160?.partner;', '\n};', """ return SS181_sources(SS160_nativeSlotsBase(frame,origin,game),frame,game);""")
 swap("e.heroines?.[h]?.location??'byf_barn1',\n  ['standing beside the grown creature'", "SSP_byfRoomId(m)||SS181_room(e,h,m),\n  ['standing beside the grown creature'")
 swap('const chain$=SSP_chainF(e),identity$=', 'const chain$=SS181_stock(SSP_chainF(e)),identity$=')
 swap("if (f?.key && (SS159_nativeSlots(f,f,game).sources.size || SS159_keyHasIdentity(image.key)))", "if (f?.key && (SS159_nativeSlots(f,f,game).sources.size || SS159_keyHasIdentity(image.key) || SS181_path(f).some(id=>SS159_BASE_TYPES.includes(id))))")
 return s.encode()
