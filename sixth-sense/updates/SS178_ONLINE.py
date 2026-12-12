#!/usr/bin/env python3
import json,sys,os,time,threading,hashlib
from pathlib import Path
from contextlib import suppress
LAUNCHER_VERSION = '1.21-dev178'

if '--version' in sys.argv:
    print(LAUNCHER_VERSION)
    raise SystemExit(0)


# The online distribution reuses the previously installed full launcher.
# Check the actual bytes, as Dev177 shipped both a small shim and a full build.
_BASE_SHA={
    '173':'1019e2984387b426158c2586474839cfe3e4ad457bc8f0f63a6116211c1a29c9',
    '174':'9f860e9484ff6d9ce3a5d8731423498cdb874fbd83209462d655a4d88c85bd11',
    '177':'af3fe94fb3ffc892d9dfbb48d234212b187262771044d87951b62a71885ddc2b',
}
def _find_base():
    home=Path.home()/'.sixth-sense-mobile'
    here=Path(__file__).resolve().parent
    seen=set()
    for n,digest in _BASE_SHA.items():
        backups=home.glob('sixth-*/online-update/launcher-backups/1.21-dev'+n+'-*.py')
        candidates=list(backups)
        for d in (here,Path.cwd()):
            for suffix in ('.py','.py.bak'):
                candidates.append(d/('SS'+n+'_FINAL_RUN'+suffix))
        for p in candidates:
            try:
                p=p.resolve()
                if p in seen or not p.is_file() or p.stat().st_size>4*1024*1024:
                    continue
                seen.add(p)
                data=p.read_bytes().replace(b'\r\n',b'\n')
                if hashlib.sha256(data).hexdigest()==digest:
                    return p,data
            except OSError:
                continue
    raise RuntimeError('기존 통합 런처 백업을 찾지 못했습니다. 원래 SS173, SS174 또는 SS177 통합 런처 파일을 확인하세요.')

_base,_code=_find_base()
_target=Path(__file__).resolve()
ns={'__name__':'ss_base','__file__':str(_target),'__package__':None}
exec(compile(_code,str(_base),'exec'),ns,ns)
del _code
ns['LAUNCHER_VERSION']=LAUNCHER_VERSION

SS174_CHOICE_GUARD = r'''<style id="ss174-choice-guard-style">
button.choice:disabled,[data-testid^="ss53-action-"]:disabled{opacity:.42!important;cursor:not-allowed!important}.ss174-lock-reason{display:block;margin-top:2px;font-size:10px;line-height:1.25;opacity:.72;white-space:normal}
</style><script id="ss174-choice-guard-script">
(()=>{if(window.__SS174_CHOICE_GUARD)return;window.__SS174_CHOICE_GUARD=1;const SEL='button.choice:not(:disabled),button[data-testid^="ss53-action-"]:not(:disabled),button[data-testid^="ss172-scene-choice-"]:not(:disabled)',DS='button.choice:disabled,button[data-testid^="ss53-action-"]:disabled';const deco=()=>{for(const b of document.querySelectorAll(DS)){if(b.querySelector(':scope > .ss174-lock-reason'))continue;const w=(b.getAttribute('title')||'').trim();if(!w||w===b.textContent.trim())continue;const s=document.createElement('span');s.className='ss174-lock-reason';s.textContent='잠김 · '+w;b.append(s)}};let q=0;new MutationObserver(()=>{if(q)return;q=1;requestAnimationFrame(()=>{q=0;deco()})}).observe(document.documentElement,{subtree:true,childList:true,attributes:true,attributeFilter:['disabled','title']});document.addEventListener('pointerup',ev=>{if(ev.button!=null&&ev.button!==0)return;if(ev.target?.closest?.(SEL))return;const st=document.elementsFromPoint?.(ev.clientX,ev.clientY)||[];let b=null;for(const el of st){const x=el?.matches?.(SEL)?el:el?.closest?.(SEL);if(x){b=x;break}}if(!b)return;const top=st[0];if(!top||top===b||b.contains(top))return;const cs=getComputedStyle(top),r=top.getBoundingClientRect(),z=parseInt(cs.zIndex)||0,huge=r.width>=innerWidth*.55&&r.height>=innerHeight*.35,m=/rgba?\([^,]+,[^,]+,[^,]+(?:,\s*([\d.]+))?\)/.exec(cs.backgroundColor||''),a=m&&m[1]!=null?Number(m[1]):1,tr=Number(cs.opacity||1)<=.12||a<=.08||cs.backgroundColor==='transparent',known=!!top.closest?.('.tutorial-shade,.ss47-overlay,.ss45-popup,.ss35-preview,.ss44-map-dialog'),dlg=!!top.closest?.('dialog[open],[role="dialog"][aria-modal="true"]');if(dlg&&!known)return;if(!(known||(huge&&tr)||(z>=2147482000&&tr)))return;ev.preventDefault();ev.stopPropagation();queueMicrotask(()=>{if(b.isConnected&&!b.disabled)b.click()})},true);if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',deco,{once:true});else deco()})();
</script>'''

def ss174_choice_guard_html(source):
    if 'id="ss174-choice-guard-script"' in source:return source
    style_end=SS174_CHOICE_GUARD.index('</style>')+len('</style>')
    style,script=SS174_CHOICE_GUARD[:style_end],SS174_CHOICE_GUARD[style_end:]
    h=source.rfind('</head>');b=source.rfind('</body>')
    if h<0 or b<0:raise RuntimeError('SS174 HTML 종료 태그 없음')
    source=source[:h]+style+'\n'+source[h:]
    b=source.rfind('</body>')
    return source[:b]+script+'\n'+source[b:]

def _ss176_schedule_restart(server,pending,spec,version):
    target=Path(__file__).resolve()
    if not target.is_file() or not os.access(target.parent,os.W_OK):
        raise RuntimeError('현재 런처 파일을 교체할 권한이 없습니다.')
    base=ns['private_base'](server.root)/'online-update'
    backups=base/'launcher-backups';backups.mkdir(mode=0o700,parents=True,exist_ok=True)
    current=target.read_bytes()
    backup=backups/(f'{LAUNCHER_VERSION}-'+str(int(time.time()))+'.py')
    ns['atomic_write'](backup,current)
    if ns['digest'](backup)!=hashlib.sha256(current).hexdigest():
        raise RuntimeError('현재 런처 백업 검증 실패')
    data=pending.read_bytes()
    expected=str(spec['sha256']).lower()
    if hashlib.sha256(data).hexdigest()!=expected:
        raise RuntimeError('pending hash mismatch')
    ns['atomic_write'](target,data)
    if hashlib.sha256(target.read_bytes()).hexdigest()!=expected:
        ns['atomic_write'](target,current)
        raise RuntimeError('새 런처 교체 검증 실패 · 기존 런처 복구')
    with suppress(OSError):pending.unlink()
    server.update_restarting=version
    argv=[sys.executable,str(target),*sys.argv[1:]];cwd=os.getcwd()
    def relaunch():
        time.sleep(1.35)
        try:
            os.chdir(cwd)
            os.execv(sys.executable,argv)
        except Exception as exc:
            try:(base/'last-restart-error.txt').write_text(repr(exc),encoding='utf-8')
            except Exception:pass
            os._exit(86)
    threading.Thread(target=relaunch,daemon=False,name='ss176-exec-restart').start()
    return backup

ns['ss171_schedule_restart']=_ss176_schedule_restart


def ss177_optional_content_html(source):
    # A save can contain records from an expansion which is not loaded now.
    # Leave those records intact for a future session with the expansion.
    pairs=(
        ('const n=St[r.id];if(r.progress=', 'const n=St[r.id];if(!n?.awaken)continue;if(r.progress='),
        ('if(a.kind==="desire"&&a.desire){const l=St[a.desire]', 'if(a.kind==="desire"&&a.desire){if(!St[a.desire]?.card)return null;const l=St[a.desire]'),
        ('n.desires.map(b=>{const k=St[b.id];', 'n.desires.map(b=>{const k=St[b.id];if(!k)return d.jsx("div",{className:"dcard box muted",children:"추가 콘텐츠 미설치 · 기록 보존 중"},b.id);'),
        ('r.desires.map(u=>d.jsxs("div",{className:"row sp",style:{fontSize:12}', 'r.desires.filter(u=>St[u.id]).map(u=>d.jsxs("div",{className:"row sp",style:{fontSize:12}'),
    )
    for old,new in pairs:
        if new in source:
            continue
        if source.count(old)!=1:
            raise RuntimeError('추가 콘텐츠 호환 처리 기준점 불일치 · '+old[:34])
        source=source.replace(old,new,1)
    return source


def ss177_barn_option_html(source):
    # The native checkbox writes localStorage outside React. Its original
    # handler refers to a nonexistent setter, so the displayed value is stale.
    before='function pua(){const e=A(a=>a.game);'
    after='function pua(){const e=A(a=>a.game),[,refreshBarnOption]=B.useState(0);'
    event='localStorage.setItem("ssp.byfImg","0")}catch(_){}s(t=>t+1)'
    fixed=event.replace('s(t=>t+1)','refreshBarnOption(t=>t+1)')
    if after in source and fixed in source:
        return source
    if source.count(before)!=1 or source.count(event)!=1:
        raise RuntimeError('목장 그림 설정 기준점 불일치')
    return source.replace(before,after,1).replace(event,fixed,1)



def ss178_inn_html(source):
    # Keep the existing facility and staff menus around the native actions.
    begin=source.index('function Bha(e){')
    end=source.index('function Fha()',begin)
    rows=source[begin:end]
    if 'player-serve' in rows:
        return source
    marker='{id:"buy-stock",'
    if rows.count(marker)!=1 or rows.count('return ')!=1:
        raise RuntimeError('여관 관리 항목을 확인할 수 없습니다.')
    helper='''const playerRow=(id,key,icon,label)=>{
 const job=Ni[key];
 return {id,label,icon,why:Ea(e)??Z4(e,key),
  detail:job.min+"분 · 기력 "+job.st+". "+(job.hint??""),run:game=>dw(game,key)};
};'''
    actions='''playerRow("player-serve","serve","shop","직접 서빙"),
playerRow("player-cook","cook","tool","직접 요리"),
playerRow("player-bar","bar","shop","바 카운터 보기"),
playerRow("player-clean","clean","tool","홀 청소"),
playerRow("player-ledger","ledger","tool","장부 정리"),'''
    rows=rows.replace('return ',helper+'return ',1).replace(marker,actions+marker,1)
    source=source[:begin]+rows+source[end:]
    old_label='k.id==="inn-open"?"여관 문 열기":"여관 문 닫기",k.run'
    label='k.id==="inn-open"?"여관 문 열기":k.id==="inn-close"?"여관 문 닫기":k.label,k.run'
    return source.replace(old_label,label,1)


def ss178_frames_html(source):
    start=source.index('function SS_hospitalityImageFrame(e,shot){')
    end=source.index('function SS_hospitalitySetupTags(',start)
    frame=source[start:end]
    tags=" const tags=[...new Set([locationTag,'indoors',...phaseTags,responseTag,...SS_hospitalityVisualTags(shot.tags,meta)].filter(Boolean))];"
    build='  const frame=Is(e,actor,key,tags,'
    if frame.count(tags)!=1 or frame.count(build)!=1:
        raise RuntimeError('예약 장면 코드 확인 실패')
    if frame.index(tags)<frame.index('const meta={'):
        frame=frame.replace(tags+'\n','',1).replace(build,' '+tags+'\n'+build,1)
    if not (frame.index('visibleParticipantCount:shown};') < frame.index(tags) < frame.index(build)):
        raise RuntimeError('예약 장면 정보 초기화 순서 오류')
    return source[:start]+frame+source[end:]


def ss178_apply(source):
    source=ss174_choice_guard_html(source)
    source=ss178_inn_html(source)
    source=ss178_frames_html(source)
    source=ss177_optional_content_html(source)
    return ss177_barn_option_html(source)

_base_html=ns['ss15_html']
def _ss178_html(data, force_server=False, *, server_pregen=False):
    original=_base_html(data,force_server,server_pregen=server_pregen)
    return ss178_apply(original.decode('utf-8')).encode('utf-8')
ns['ss15_html']=_ss178_html

if __name__=='__main__':
    try:ns['main']()
    except KeyboardInterrupt:pass
