"""Declara o espaço de entrada dos campos RGB. Nenhum componente é convertido."""
import fitz,re,hashlib,json
from pathlib import Path
from PIL import ImageCms
import numpy as np
src=Path('../alvo/CAMP_HP815_4200_Contex_R24.pdf')
dst=Path('CAMP_HP815_4200_Contex_R24_sRGB.pdf')
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(src.read_bytes())=='aac64ad8245aef630ee2dbbcbf2d4db0b5b9c59af5634afeaf98647dbec6ba23'
icc=Path('/usr/share/color/icc/sRGB.icc')
pat=rb'(?m)^([.0-9]+ [.0-9]+ [.0-9]+) rg$'
def converter():
 prof=ImageCms.getOpenProfile(str(icc)).profile
 assert prof.profile_description=='sRGB' and prof.copyright=='no copyright, use freely'
 with fitz.open(src) as doc:
  pg=doc[0]
  assert doc.xref_get_key(pg.xref,'Resources/ColorSpace')==('null','null')
  dados=pg.read_contents()
  assert len(re.findall(pat,dados))==dados.count(b' rg')==288
  ref=doc.get_new_xref()
  doc.update_object(ref,'<< /N 3 /Alternate /DeviceRGB >>')
  doc.update_stream(ref,icc.read_bytes(),compress=True)
  doc.xref_set_key(pg.xref,'Resources/ColorSpace',f'<< /CorIT8 [ /ICCBased {ref} 0 R ] >>')
  novo=re.sub(pat,rb'/CorIT8 cs \1 scn',dados)
  doc.update_stream(pg.get_contents()[0],novo,compress=True)
  doc.set_metadata(dict(doc.metadata,title='CAMP | HP 815mfp e 4200 | R24 | Carta com perfil sRGB',subject='Prova de bancada em escala 1:1. Perfil sRGB somente nos 288 campos da carta.'))
  doc.save(dst,deflate=True,no_new_id=True)
 with fitz.open(src) as antes,fitz.open(dst) as depois:
  x,y=antes[0],depois[0];assert x.rect==y.rect and x.get_text()==y.get_text()
  dados=y.read_contents()
  assert dados.count(b'/CorIT8 cs')==288
  assert re.sub(rb'(?m)^/CorIT8 cs ([.0-9]+ [.0-9]+ [.0-9]+) scn$',rb'\1 rg',dados)==x.read_contents()
  assert depois.xref_stream(ref)==icc.read_bytes()
  r=dict(original=sha(src.read_bytes()),arquivo=sha(dst.read_bytes()),icc=sha(icc.read_bytes()),mm=[round(s*25.4/72,3) for s in (x.rect.width,x.rect.height)],campos=288)
  for d in (72,200,424):
   clip=fitz.Rect(3.3*72,72,11.3*72,8*72) if d!=72 else x.rect
   u,v=[np.frombuffer(t.get_pixmap(clip=clip,dpi=d).samples,dtype='u1') for t in (x,y)]
   r[d]=dict(componentes=len(u),diferentes=int(np.sum(u!=v)),maximo=int(abs(u.astype('i2')-v).max()))
  (Path('perfil.json')).write_text(json.dumps(r,indent=2)+'\n')
  print(r)
if __name__=='__main__':converter()
