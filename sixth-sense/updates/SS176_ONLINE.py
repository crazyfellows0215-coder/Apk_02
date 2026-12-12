#!/usr/bin/env python3
import json,sys,os,time,threading,hashlib
from pathlib import Path
from contextlib import suppress
LAUNCHER_VERSION = '1.21-dev176'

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

if __name__=='__main__':
    try:ns['main']()
    except KeyboardInterrupt:pass
