"""Build Dev181 from verified Dev180 plus the two installed, patched game files.

python build.py /path/to/standard.html /path/to/rosalyn.html --output SS181_ONLINE.py
The inputs are read only. No save or work directory is included in the package.
"""
import argparse,hashlib,runpy,sys
from pathlib import Path
from patch import page
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from runtime_bundle import pack

def main():
 p=argparse.ArgumentParser()
 p.add_argument('standard',type=Path)
 p.add_argument('rosalyn',type=Path)
 p.add_argument('--parent',type=Path,default=HERE.parents[1]/'updates'/'SS180_ONLINE.py')
 p.add_argument('--output',type=Path,default=Path('SS181_ONLINE.py'))
 p.add_argument('--pages',type=Path)
 opts=p.parse_args()
 if opts.output.resolve() in {a.resolve() for a in (opts.standard,opts.rosalyn,opts.parent)}:
  raise ValueError('Specify a new output file')
 raw=opts.parent.read_bytes()
 sha=lambda data:hashlib.sha256(data).hexdigest()
 if sha(raw)!='bdec06729074257102267a587454992595c25047692092964838943060709b4a':
  raise ValueError('Dev180 hash mismatch')
 parent=runpy.run_path(str(opts.parent))
 def inputs():
  for name,path,expected in [('standard',opts.standard,parent['FINAL_SHA']),('ros',opts.rosalyn,parent['ROSALYN_FINAL_SHA'])]:
   data=path.read_bytes()
   if sha(data)!=expected: raise ValueError('Unexpected '+name+' base')
   pages={}
   for mode in ('local','host','pregen'):
    prior=parent['ss15_html'](data,mode=='host',server_pregen=mode=='pregen')
    updated=page(prior)
    pages[mode]=updated
    if opts.pages:
     opts.pages.mkdir(parents=True,exist_ok=True)
     (opts.pages/(name+'-'+mode+'.html')).write_bytes(updated)
   yield data,pages
 catalog,digest,blob=pack(inputs())
 old=raw.decode()
 s=old[:old.index('\nSS_ENGINE_INDEX=')].replace("LAUNCHER_VERSION = '1.21-dev180'","LAUNCHER_VERSION = '1.21-dev181'")
 s+='\nSS_ENGINE_INDEX='+repr(catalog)+'\nSS_ENGINE_DIGEST='+repr(digest)+'\nSS_ENGINE_DATA=(\n'
 s+=''.join(repr(blob[i:i+120])+'\n' for i in range(0,len(blob),120))+')\n'
 s+=old[old.rindex("\nif __name__=='__main__':"):]
 compile(s,str(opts.output),'exec')
 binary=s.encode()
 opts.output.write_bytes(binary)
 print(len(binary),sha(binary))
if __name__=='__main__':main()
