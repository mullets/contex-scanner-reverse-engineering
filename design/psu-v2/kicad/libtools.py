import re, uuid, sexpdata
from sexpdata import Symbol as S
LIBDIR='/usr/share/kicad/symbols'
_cache={}
def _libtext(lib):
    if lib not in _cache: _cache[lib]=open(f'{LIBDIR}/{lib}.kicad_sym').read()
    return _cache[lib]
def _block(text,start):
    d=0;i=start
    while True:
        c=text[i]
        if c=='(':d+=1
        elif c==')':
            d-=1
            if d==0:return text[start:i+1]
        elif c=='"':
            i+=1
            while text[i]!='"':
                if text[i]=='\\':i+=1
                i+=1
        i+=1
def raw_symbol(lib,name):
    t=_libtext(lib); i=t.find(f'(symbol "{name}"')
    if i<0: raise KeyError(f'{lib}:{name}')
    return _block(t,i)
def children(blk):
    # top-level child blocks of a symbol block
    out=[];i=blk.find('(',1)
    while i!=-1 and i<len(blk)-1:
        b=_block(blk,i); out.append(b); i=blk.find('(',i+len(b))
    return out
def flat_symbol(lib,name):
    blk=raw_symbol(lib,name)
    m=re.search(r'\(extends "([^"]+)"\)',blk)
    if not m:
        base=blk; basename=name; props=None
    else:
        basename=m.group(1); base=flat_symbol_raw(lib,basename)
        props=[c for c in children(blk) if c.startswith('(property')]
    # rename
    out=base.replace(f'(symbol "{basename}"',f'(symbol "{lib}:{name}"',1)
    out=out.replace(f'(symbol "{basename}_',f'(symbol "{name}_')
    if props is not None:
        ch=children(out)
        baseprops=[c for c in ch if c.startswith('(property')]
        for bp in baseprops: out=out.replace(bp,'',1)
        # insert props after header line (after in_bom/on_board)
        k=out.find('(property') if '(property' in out else None
        ins=out.find('(symbol "',10)
        out=out[:ins]+'\n'.join(props)+'\n'+out[ins:]
    return out
def flat_symbol_raw(lib,name):
    blk=raw_symbol(lib,name)
    m=re.search(r'\(extends "([^"]+)"\)',blk)
    if not m: return blk
    s=flat_symbol(lib,name)
    return s.replace(f'(symbol "{lib}:{name}"',f'(symbol "{name}"',1)
def pins(lib,name):
    s=flat_symbol(lib,name)
    data=sexpdata.loads(s)
    res=[]
    for sub in data:
        if isinstance(sub,list) and sub and sub[0]==S('symbol'):
            nm=sub[1]; u=int(nm.rsplit('_',2)[1])
            for el in sub:
                if isinstance(el,list) and el and el[0]==S('pin'):
                    at=[e for e in el if isinstance(e,list) and e[0]==S('at')][0]
                    num=[e for e in el if isinstance(e,list) and e[0]==S('number')][0][1]
                    pname=[e for e in el if isinstance(e,list) and e[0]==S('name')][0][1]
                    res.append(dict(unit=u,num=str(num),name=pname,x=float(at[1]),y=float(at[2]),ang=float(at[3]) if len(at)>3 else 0,etype=str(el[1])))
    return res
def bbox(lib,name):
    p=pins(lib,name)
    xs=[q['x'] for q in p] or [0]; ys=[q['y'] for q in p] or [0]
    return min(xs),max(xs),min(ys),max(ys)
