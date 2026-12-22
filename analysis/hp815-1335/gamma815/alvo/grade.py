"""Extrai a grade nominal usada como controle de domínio em gammaCalc."""
from smalvo import test,janela
import hashlib,fitz,numpy as np
from pathlib import Path
p=Path('CAMP_HP815_4200_Contex_R24.pdf')
assert hashlib.sha256(p.read_bytes()).hexdigest()=='aac64ad8245aef630ee2dbbcbf2d4db0b5b9c59af5634afeaf98647dbec6ba23'
x,y,w,h=janela(42,2)[1]
with fitz.open(p)as doc:
 pix=doc[0].get_pixmap(dpi=200,clip=fitz.Rect(*[i*72/1200 for i in (x,y,x+w,y+h)]))
 a=np.frombuffer(pix.samples,'u1').reshape(pix.height,pix.width,3)[:1400,:1600]
 pc,cor,*_=test(a,200)
 assert pc=='0x440d54'
 np.save('R24.npy',cor)
 assert hashlib.sha256(Path('R24.npy').read_bytes()).hexdigest()=='86e55b492187b7401c74e67a656f972731b9eb95ad42359e41bf225c59a518f0'
