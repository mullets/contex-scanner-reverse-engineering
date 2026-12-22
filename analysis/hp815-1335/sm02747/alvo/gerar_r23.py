"""Duas tintas de fundo da moldura, uma só intervenção no padrão de prova."""
import fitz,hashlib
from pathlib import Path
def gerar():
 p=Path('CAMP_HP815_4200_Contex_R22.pdf'); assert hashlib.sha256(p.read_bytes()).hexdigest()=='e1deb72563d29aceabcabddbd17ba9a03df8282dfdcb5aa39266ebd567f52420'
 dest=Path('CAMP_HP815_4200_Contex_R23.pdf')
 with fitz.open(p) as doc:
  pg=doc[0];old=pg.read_contents()
  assert old.count(b'.4 g\n')==2 and old.count(b'R22')==3
  new=old.replace(b'.4 g\n',b'.49 g\n').replace(b'R22',b'R23')
  doc.update_stream(pg.get_contents()[0],new)
  doc.set_metadata(dict(doc.metadata,title=doc.metadata['title'].replace('R22','R23')))
  doc.save(dest,deflate=True,no_new_id=True)
 with fitz.open(dest) as doc:assert doc[0].read_contents()==new
 print(dest,hashlib.sha256(dest.read_bytes()).hexdigest())
if __name__=='__main__':gerar()
