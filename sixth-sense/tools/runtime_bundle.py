"""Build a deterministic offline runtime pack from two checked base files and six tested pages."""
from pathlib import Path
import hashlib,json,zlib,struct,base64,sys
from time import monotonic

def sha(data):
    return hashlib.sha256(data).hexdigest()

def delta(src,dst):
    # List literal spans and copies from a single immutable base.
    anchors={src[o:o+48]:o for o in range(0,len(src)-48,512)}
    p=t=0
    data=bytearray()
    while p<len(dst)-48:
        k=anchors.get(dst[p:p+48])
        if k is None:
            p+=1
            continue
        i,j=p,k
        for stride in (256,64,16,4,1):
            while i-t>=stride and j>=stride and src[j-stride:j]==dst[i-stride:i]:
                i-=stride;j-=stride
        p+=48;k+=48
        for stride in (8192,1024,256,64,16,4,1):
            while p+stride<=len(dst) and k+stride<=len(src) and src[k:k+stride]==dst[p:p+stride]:
                p+=stride;k+=stride
        data.extend(struct.pack('>III',i-t,j,k-j))
        data.extend(dst[t:i])
        t=p
    data.extend(struct.pack('>III',len(dst)-t,0,0))
    data.extend(dst[t:])
    return bytes(data)

def pack(sources):
    data=bytearray()
    catalog={}
    common=None
    for base,pages in sources:
        entry=catalog[sha(base)]={}
        for mode,page in pages.items():
            binary=delta(base if mode=='local' else pages['local'],page)
            codec='plain'
            if mode=='local':
                if common is None:
                    common=binary
                    codec='shared'
                else:
                    binary=delta(common,binary)
                    codec='reuse'
            entry[mode]=[sha(page),len(page),len(data),len(binary),codec]
            data.extend(binary)
    payload=zlib.compress(data,7)
    return catalog,sha(payload),base64.b64encode(payload).decode('ascii')

if __name__=='__main__':
    # Each input directory contains base.html and finished local/host/pregen pages.
    def read(folder):
        return (folder/'base.html').read_bytes(),{mode:(folder/(mode+'.html')).read_bytes() for mode in ('local','host','pregen')}
    print(json.dumps(pack(read(Path(p)) for p in sys.argv[1:])))
