"""Static evidence and independent decoding, not x86 execution or scanner calibration."""
import hashlib,struct,json,sys
from pathlib import Path
import fitz,numpy as np
from build import sample,MARK
root=Path(sys.argv[1]);pdf=Path(sys.argv[2]);b=(root/'SM.exe').read_bytes()
assert hashlib.sha256(b).hexdigest()=='aa18b952b3f8cb5307de1ee82ab98610ad8e21bcb1a8f80802984aa39e4385cc'
# PE sections .text and .rdata VMA - file offset = 0x400000 in this build.
def at(a,n):return b[a-0x400000:a-0x400000+n]
def f(a):return struct.unpack('<d',at(a,8))[0]
default={'white':[f(0x4742f0),f(0x46cce0),f(0x46cce0)],'black':[f(0x4742e8),f(0x46cce0),f(0x46cce0)],'ref':at(0x4742d8,12).split(b'\0')[0].decode(),'fraction':f(0x46e650)}
assert default==dict(white=[95,0,0],black=[21,0,0],ref='IT8data.it8',fraction=1/256)
# independently implement field ordering inferred from 0x40d9e0 and 0x40dc70.
def decode(bits):
    if not bits[[0,1,18,19]].all():raise ValueError('bars')
    words=[]
    for i in range(40):
        row,half=i%20,i//20;v=bits[row,half*20:half*20+20]
        if row not in (0,1,18,19) and max(0,int(v[:16].sum())-1)!=int(v[16:]@np.array([8,4,2,1])):
            raise ValueError('control')
        words.append(int(v[:16]@2**np.arange(15,-1,-1)))
    def lab(v):return (-1 if v&0x8000 else 1)*((v>>8&127)+(v&255)*default['fraction'])
    return {'version':words[2],'white':[lab(v) for v in words[3:6]],'black':[lab(v) for v in words[6:9]],'filename':bytes(words[22:30]).decode().strip()+'.it8','field9':words[9]}
with fitz.open(pdf) as d: bits=sample(d[0],MARK,600)
decoded=decode(bits)
assert decoded==dict(version=3,white=[95,0,0],black=[21,0,0],filename='IT8DATA.it8',field9=1)
# Mutate one actual data/control module or erase all, independent checks.
controls={}
for name,idx in [('field_version',(2,14)),('field_control',(2,19)),('blank',None)]:
    v=bits.copy()
    if idx:v[idx]^=True
    else:v[:]=False
    try:decode(v);controls[name]='accepted'
    except ValueError as e:controls[name]=str(e)
assert set(controls.values())<=set(['control','bars'])
def it8(path):
    text=path.read_text();rows=[l.split() for l in text.split('BEGIN_DATA\n')[1].split('END_DATA')[0].splitlines() if l.strip()]
    assert len(rows)==288 and len(set(x[0] for x in rows))==288
    return {r[0]:np.array(list(map(float,r[1:7]))) for r in rows}
a,c=it8(root/'it8data.it8'),it8(root/'c90701xx.it8');assert a.keys()==c.keys()
de=np.array([np.linalg.norm(a[k][3:]-c[k][3:]) for k in a])
mx=np.array([[3.1338561,-1.6168667,-.4906146],[-.9787684,1.9161415,.033454],[.0719453,-.2289914,1.4052427]])
outside=sum(bool(np.any((v<0)|(v>1))) for v in [mx@(x[:3]/100) for x in a.values()])
result=dict(default=default,independent_marker_decode=decoded,controls=controls,lot_comparison={'n':288,'deltaE76_min':float(de.min()),'deltaE76_mean':float(de.mean()),'deltaE76_max':float(de.max()),'max_patch':list(a)[int(de.argmax())],'default_srgb_out_of_gamut':outside},method='static PE constants and independent marker interpretation; no native execution')
print(json.dumps(result,indent=2))
