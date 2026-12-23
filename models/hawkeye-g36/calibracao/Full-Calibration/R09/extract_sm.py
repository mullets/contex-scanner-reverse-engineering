"""Extract four known records of the original SM 2.1 build 3185.
Input: Data1.hdr, Data2.cab from outer MS CAB at installer offset 296485.
No original software executed. Output is private and should not be committed."""
from pathlib import Path
import sys,struct,zlib,hashlib,json
root=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(exist_ok=True)
hdr=(root/'Data1.hdr').read_bytes();cab=(root/'Data2.cab').read_bytes()
assert hashlib.sha256(hdr).hexdigest()=='750c20b271d5cf7da4d97dcfbaf69b5c7a0035bf88c9c53e3292a759eab7977c'
base=0x437d
res=[]
for name,ptr in [('SM.exe',30658),('IT8sheet.bmp',28657),('it8data.it8',28135),('c90701xx.it8',24655)]:
    off_name=struct.unpack_from('<I',hdr,ptr)[0]+base
    assert hdr[off_name:].split(b'\0',1)[0].decode()==name
    flags=struct.unpack_from('<H',hdr,ptr-58)[0];size,packed,offset=struct.unpack_from('<QQQ',hdr,ptr-56)
    assert flags==4
    expected=hdr[ptr-32:ptr-16].hex();data=cab[offset:offset+packed];pos=0;parts=[]
    while pos<len(data):
        n=struct.unpack_from('<H',data,pos)[0];pos+=2;assert 0<n<=len(data)-pos
        parts.append(zlib.decompress(data[pos:pos+n],-15));pos+=n
    b=b''.join(parts);assert len(b)==size and hashlib.md5(b).hexdigest()==expected
    (out/name).write_bytes(b)
    res.append(dict(name=name,descriptor_ptr=ptr,name_offset=off_name,flags=flags,offset=offset,packed=packed,size=size,blocks=len(parts),md5=expected,sha256=hashlib.sha256(b).hexdigest()))
print(json.dumps(res,indent=2))
