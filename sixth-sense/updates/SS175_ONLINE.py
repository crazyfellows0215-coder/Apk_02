#!/usr/bin/env python3
import json,sys,os,time,threading,hashlib
from pathlib import Path
LAUNCHER_VERSION = '1.21-dev175'

if '--version' in sys.argv:
    print(LAUNCHER_VERSION)
    raise SystemExit(0)

def _find_base():
    home=Path.home()/'.sixth-sense-mobile'
    candidates=[]
    candidates += sorted(home.glob('sixth-*/online-update/launcher-backups/1.21-dev173-*.py'),key=lambda p:p.stat().st_mtime,reverse=True)
    candidates += [Path.cwd()/'SS173_FINAL_RUN.py',Path.cwd()/'SS173_FINAL_RUN.py.bak']
    for p in candidates:
        try:
            if p.is_file() and "LAUNCHER_VERSION = '1.21-dev173'" in p.read_text(encoding='utf-8',errors='ignore'):
                return p.resolve()
        except OSError:
            pass
    raise RuntimeError('Dev173 기준 런처를 찾지 못했습니다. 같은 폴더의 SS173_FINAL_RUN.py를 지우지 말고 다시 실행하세요.')

_base=_find_base()
_target=Path(__file__).resolve()
ns={'__name__':'ss173_base','__file__':str(_target),'__package__':None}
exec(compile(_base.read_text(encoding='utf-8'),str(_base),'exec'),ns,ns)
ns['LAUNCHER_VERSION']=LAUNCHER_VERSION

SS174_CHOICE_GUARD = r"""
<style id="ss174-choice-guard-style">
button.choice:disabled,[data-testid^="ss53-action-"]:disabled{opacity:.42!important;cursor:not-allowed!important}
.ss174-lock-reason{display:block;margin-top:2px;font-size:10px;line-height:1.25;opacity:.72;white-space:normal}
</style>
<script id="ss174-choice-guard-script">
(()=>{if(window.__SS174_CHOICE_GUARD)return;window.__SS174_CHOICE_GUARD=1;
 const SEL='button.choice:not(:disabled),button[data-testid^="ss53-action-"]:not(:disabled),button[data-testid^="ss172-scene-choice-"]:not(:disabled)';
 const disabledSel='button.choice:disabled,button[data-testid^="ss53-action-"]:disabled';
 const decorate=()=>{
   for(const b of document.querySelectorAll(disabledSel)){
     if(b.querySelector(':scope > .ss174-lock-reason'))continue;
     const why=(b.getAttribute('title')||'').trim();
     if(!why||why===b.textContent.trim())continue;
     const s=document.createElement('span');s.className='ss174-lock-reason';s.textContent='잠김 · '+why;b.append(s);
   }
 };
 let scheduled=false;const schedule=()=>{if(scheduled)return;scheduled=true;requestAnimationFrame(()=>{scheduled=false;decorate()})};
 new MutationObserver(schedule).observe(document.documentElement,{subtree:true,childList:true,attributes:true,attributeFilter:['disabled','title']});
 document.addEventListener('pointerup',ev=>{
   if(ev.button!=null&&ev.button!==0)return;
   const direct=ev.target?.closest?.(SEL);if(direct)return;
   const stack=document.elementsFromPoint?.(ev.clientX,ev.clientY)||[];
   let btn=null;for(const el of stack){const b=el?.matches?.(SEL)?el:el?.closest?.(SEL);if(b){btn=b;break}}
   if(!btn)return;
   const top=stack[0];if(!top||top===btn||btn.contains(top))return;
   const cs=getComputedStyle(top),rect=top.getBoundingClientRect();
   const z=Number.parseInt(cs.zIndex)||0,huge=rect.width>=innerWidth*.55&&rect.height>=innerHeight*.35;
   const alpha=(()=>{const m=/rgba?\([^,]+,[^,]+,[^,]+(?:,\s*([\d.]+))?\)/.exec(cs.backgroundColor||'');return m&&m[1]!=null?Number(m[1]):1})();
   const transparent=Number(cs.opacity||1)<=.12||alpha<=.08||cs.backgroundColor==='transparent';
   const staleKnown=!!top.closest?.('.tutorial-shade,.ss47-overlay,.ss45-popup,.ss35-preview,.ss44-map-dialog');
   const liveDialog=!!top.closest?.('dialog[open],[role="dialog"][aria-modal="true"]');
   if(liveDialog&&!staleKnown)return;
   if(!(staleKnown||(huge&&transparent)||(z>=2147482000&&transparent)))return;
   ev.preventDefault();ev.stopPropagation();
   console.warn('[SS174] blocked choice recovered',top,btn);
   queueMicrotask(()=>{if(btn.isConnected&&!btn.disabled)btn.click()});
 },true);
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',decorate,{once:true});else decorate();
})();
</script>
"""

def ss174_choice_guard_html(source):
    if 'id="ss174-choice-guard-script"' in source:return source
    h=source.rfind('</head>')
    if h<0:raise RuntimeError('SS174 head 종료 태그 없음')
    style_end=SS174_CHOICE_GUARD.index('</style>')+len('</style>')
    style=SS174_CHOICE_GUARD[:style_end];script=SS174_CHOICE_GUARD[style_end:]
    source=source[:h]+style+'\n'+source[h:]
    b=source.rfind('</body>')
    if b<0:raise RuntimeError('SS174 body 종료 태그 없음')
    return source[:b]+script+'\n'+source[b:]

_base_html=ns['ss15_html']
def _patched_html(data, force_server=False, *, server_pregen=False):
    original=_base_html(data, force_server, server_pregen=server_pregen)
    return ss174_choice_guard_html(original.decode('utf-8')).encode('utf-8')
ns['ss15_html']=_patched_html

def _ss175_schedule_restart(server,pending,spec,version):
    target=Path(__file__).resolve()
    if not target.is_file() or not os.access(target.parent,os.W_OK):
        raise RuntimeError('현재 런처 파일을 교체할 권한이 없습니다.')
    base=ns['private_base'](server.root)/'online-update'
    backups=base/'launcher-backups';backups.mkdir(mode=0o700,parents=True,exist_ok=True)
    backup=backups/(f'{LAUNCHER_VERSION}-'+str(int(time.time()))+'.py')
    ns['atomic_write'](backup,target.read_bytes())
    if ns['digest'](backup)!=ns['digest'](target):
        raise RuntimeError('현재 런처 백업 검증 실패')
    if hashlib.sha256(pending.read_bytes()).hexdigest()!=spec['sha256']:
        raise RuntimeError('pending hash mismatch')
    os.replace(pending,target)
    server.update_restarting=version
    argv=[sys.executable,str(target),*sys.argv[1:]]
    cwd=os.getcwd()
    def relaunch():
        time.sleep(1.25)
        try:
            os.chdir(cwd)
            os.execv(sys.executable,argv)
        except Exception as exc:
            try:
                (base/'last-restart-error.txt').write_text(repr(exc),encoding='utf-8')
            except Exception:
                pass
            os._exit(86)
    threading.Thread(target=relaunch,daemon=False,name='ss175-exec-restart').start()
    return backup

ns['ss171_schedule_restart']=_ss175_schedule_restart

if __name__=='__main__':
    try: ns['main']()
    except KeyboardInterrupt: pass
