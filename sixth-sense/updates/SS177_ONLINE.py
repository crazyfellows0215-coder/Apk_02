#!/usr/bin/env python3
import json,sys,os,time,threading,hashlib
from pathlib import Path
from contextlib import suppress
LAUNCHER_VERSION = '1.21-dev177'

if '--version' in sys.argv:
    print(LAUNCHER_VERSION)
    raise SystemExit(0)

def _find_base():
    home=Path.home()/'.sixth-sense-mobile'
    here=Path(__file__).resolve().parent
    candidates=[]
    candidates += sorted(home.glob('sixth-*/online-update/launcher-backups/1.21-dev173-*.py'),key=lambda p:p.stat().st_mtime,reverse=True)
    candidates += [here/'SS173_FINAL_RUN.py',here/'SS173_FINAL_RUN.py.bak',Path.cwd()/'SS173_FINAL_RUN.py',Path.cwd()/'SS173_FINAL_RUN.py.bak']
    seen=set()
    for p in candidates:
        try:
            p=p.resolve()
            if p in seen: continue
            seen.add(p)
            if p.is_file() and "LAUNCHER_VERSION = '1.21-dev173'" in p.read_text(encoding='utf-8',errors='ignore'):
                return p
        except OSError:
            pass
    raise RuntimeError('Dev173 기준 런처를 찾지 못했습니다. Dev173 백업 또는 SS173_FINAL_RUN.py가 필요합니다.')

_base=_find_base()
_target=Path(__file__).resolve()
ns={'__name__':'ss173_base','__file__':str(_target),'__package__':None}
exec(compile(_base.read_text(encoding='utf-8'),str(_base),'exec'),ns,ns)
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

_base_html=ns['ss15_html']
def _patched_html(data, force_server=False, *, server_pregen=False):
    original=_base_html(data, force_server, server_pregen=server_pregen)
    return ss174_choice_guard_html(original.decode('utf-8')).encode('utf-8')
ns['ss15_html']=_patched_html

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


SS177_PLAYER_MANAGE_OLD = r'''function Bha(e){const a=Ea(e),s=e.player.location==="hall",r=X4(e);return[{id:r?"inn-close":"inn-open",label:r?"영업 마감":"영업 시작",icon:"shop",why:a??(s?!r&&(e.min<7*60||e.min>=Of)?"07:00부터 마감 전까지 열 수 있습니다.":null:"홀에서 실행할 수 있습니다."),detail:r?"새 손님을 받지 않고 홀을 서서히 비웁니다. 방 손님은 그대로 머뭅니다. 일찍 닫으면 수입이 줄어들 수 있습니다.":"여관의 문을 열어 손님을 받습니다. 일반 영업 시간은 10:00~22:00이며, 일찍 열면 손님 기회와 잡일이 늘어납니다.",run:n=>r?ide(n):tde(n)},{id:"buy-stock",label:"재료 구매",icon:"bag",why:a??f$(e),detail:`재료 10개 · ${Hk(e)}금화 · 15분 · 기력 소모 없음. 장부 할인은 홀 구매와 공통으로 다음 한 번에 적용됩니다.`,run:ede},{id:"tidy-rooms",label:"방 정리",icon:"tool",why:a??xS(e),detail:"30분 · 기력 3. 평판은 하루 첫 번째 +1, 그 뒤로는 +0.2입니다.",run:kF}]}'''

SS177_PLAYER_MANAGE_NEW = r'''function Bha(e){const a=Ea(e),s=e.player.location==="hall",r=X4(e),o=(n,t,i,l)=>{const c=Ni[t];return{id:n,label:l??c.label,icon:i,why:a??Z4(e,t),detail:c.min+"분 · 기력 "+c.st+". "+(c.hint??""),run:h=>dw(h,t)}};return[{id:r?"inn-close":"inn-open",label:r?"영업 마감":"영업 시작",icon:"shop",why:a??(s?!r&&(e.min<7*60||e.min>=Of)?"07:00부터 마감 전까지 열 수 있습니다.":null:"홀에서 실행할 수 있습니다."),detail:r?"새 손님을 받지 않고 홀을 서서히 비웁니다. 방 손님은 그대로 머뭅니다. 일찍 닫으면 수입이 줄어들 수 있습니다.":"여관의 문을 열어 손님을 받습니다. 일반 영업 시간은 10:00~22:00이며, 일찍 열면 손님 기회와 잡일이 늘어납니다.",run:n=>r?ide(n):tde(n)},o("player-serve","serve","shop","직접 서빙"),o("player-cook","cook","tool","직접 요리"),o("player-bar","bar","shop","바 카운터 보기"),o("player-clean","clean","tool","홀 청소"),o("player-ledger","ledger","tool","장부 정리"),{id:"buy-stock",label:"재료 구매",icon:"bag",why:a??f$(e),detail:`재료 10개 · ${Hk(e)}금화 · 15분 · 기력 소모 없음. 장부 할인은 홀 구매와 공통으로 다음 한 번에 적용됩니다.`,run:ede},{id:"tidy-rooms",label:"방 정리",icon:"tool",why:a??xS(e),detail:"30분 · 기력 3. 평판은 하루 첫 번째 +1, 그 뒤로는 +0.2입니다.",run:kF}]}'''

def ss177_player_manage_html(source):
    if source.count(SS177_PLAYER_MANAGE_OLD)!=1:
        raise RuntimeError('SS177 여관 관리 플레이어 직접 작업 기준점 불일치')
    return source.replace(SS177_PLAYER_MANAGE_OLD,SS177_PLAYER_MANAGE_NEW,1)

_ss177_prev_html=ns['ss15_html']
def _ss177_html(data, force_server=False, *, server_pregen=False):
    original=_ss177_prev_html(data, force_server, server_pregen=server_pregen)
    return ss177_player_manage_html(original.decode('utf-8')).encode('utf-8')
ns['ss15_html']=_ss177_html

if __name__=='__main__':
    try:ns['main']()
    except KeyboardInterrupt:pass
