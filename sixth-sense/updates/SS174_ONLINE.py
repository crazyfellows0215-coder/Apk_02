#!/usr/bin/env python3
import json,sys
from pathlib import Path
LAUNCHER_VERSION = '1.21-dev174'

if '--version' in sys.argv:
    print(LAUNCHER_VERSION)
    raise SystemExit(0)

def _find_base():
    home=Path.home()/'.sixth-sense-mobile'
    reqs=sorted(home.glob('sixth-*/online-update/restart-*.json'),key=lambda p:p.stat().st_mtime,reverse=True)
    for req in reqs:
        try:
            data=json.loads(req.read_text(encoding='utf-8'))
            if data.get('version')!=LAUNCHER_VERSION: continue
            p=Path(data.get('backup',''))
            if p.is_file() and "LAUNCHER_VERSION = '1.21-dev173'" in p.read_text(encoding='utf-8',errors='ignore'):
                return p
        except Exception: pass
    backs=sorted(home.glob('sixth-*/online-update/launcher-backups/1.21-dev173-*.py'),key=lambda p:p.stat().st_mtime,reverse=True)
    if backs:return backs[0]
    raise RuntimeError('Dev173 백업 런처를 찾지 못했습니다. Dev173에서 온라인 업데이트를 다시 적용하세요.')

_base=_find_base()
ns={'__name__':'ss173_base','__file__':str(Path(__file__).resolve()),'__package__':None}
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
    style=SS174_CHOICE_GUARD[:style_end]
    script=SS174_CHOICE_GUARD[style_end:]
    source=source[:h]+style+'\n'+source[h:]
    b=source.rfind('</body>')
    if b<0:raise RuntimeError('SS174 body 종료 태그 없음')
    return source[:b]+script+'\n'+source[b:]

_base_html=ns['ss15_html']
def _patched_html(data, force_server=False, *, server_pregen=False):
    original=_base_html(data, force_server, server_pregen=server_pregen)
    return ss174_choice_guard_html(original.decode('utf-8')).encode('utf-8')
ns['ss15_html']=_patched_html

if __name__=='__main__':
    try: ns['main']()
    except KeyboardInterrupt: pass
