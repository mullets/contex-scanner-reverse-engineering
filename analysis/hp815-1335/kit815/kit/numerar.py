"""Atualiza apenas títulos já existentes, sem acrescentar alvos ópticos."""
import fitz,hashlib,json
from pathlib import Path
raiz=Path(__file__).resolve().parent
dados=[
 ('815-01-R03','CAMP_HP815_Ajuste_Optico_R03.pdf','Ajuste óptico',b'02     AJUSTE',b'815-01-R03     AJUSTE'),
 ('815-02-R01','CAMP_HP815_Foco_R01.pdf','Foco',b'CAMP    /    HP 815mfp     +     4200)',b'CAMP    /    HP 815mfp     +     4200    /    815-02-R01)'),
 ('815-03-R24','gammaR24/CAMP_HP815_4200_Contex_R24_sRGB.pdf','Alinhamento e cor | sRGB',b'CAMP     /     HP Designjet 815mfp',b'CAMP     /     815-03-R24     /     HP Designjet 815mfp')]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
saida=[]
for codigo,arq,titulo,b,c in dados:
 p=raiz.parent/arq;out=raiz/(codigo+'.pdf')
 with fitz.open(p)as d:
  s=d[0];old=s.read_contents();assert len(s.get_contents())==1 and old.count(b)==1
  new=old.replace(b,c)
  if codigo=='815-02-R01':new=new.replace(b'(01     FOCO',b'(FOCO')
  d.update_stream(s.get_contents()[0],new)
  d.set_metadata(dict(d.metadata,title='CAMP | '+codigo+' | '+titulo,subject='HP 815mfp | Prova de bancada | Escala 100%'))
  d.save(out,no_new_id=True)
 with fitz.open(out)as x:
  u=x[0]
  assert u.read_contents()==new
  print(codigo,u.get_text()[:145],len(u.search_for(codigo)),flush=True)
  assert u.search_for(codigo)
  h=dict(codigo=codigo,mm=[round(a*25.4/72,2)for a in [u.rect.width,u.rect.height]],original=sha(p),pdf=sha(out))
  if codigo.endswith('R24'):
   assert new.count(b'/CorIT8 cs')==288
   h['icc']=next(hashlib.sha256(x.xref_stream(i)).hexdigest() for i in range(1,x.xref_length()) if x.xref_is_stream(i) and x.xref_get_key(i,'N')==('int','3'))
   assert h['icc']=='2a92d4bae450b76d8b0aa42193df974d75f62738ecebf74f01c5e75b12a95796'
  saida.append(h)
(raiz/'codigos.json').write_text(json.dumps(saida,indent=2)+'\n')
