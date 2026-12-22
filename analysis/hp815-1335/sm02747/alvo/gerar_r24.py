"""Separa as duas regiões medidas pelo localizador de moldura do SM."""
import fitz,hashlib
from pathlib import Path
R24=Path('CAMP_HP815_4200_Contex_R24.pdf')
ORIG=b'.4 g\nn 90.4200 429.3800 190.0000 112.6400 re f*'
NOVO=(b'.49 g\nn 87.1200 429.3800 196.6000 112.6400 re f*\n'
      b'.4 g\nn 92.7200 429.3800 185.4000 112.6400 re f*')
def gerar():
    p=Path('CAMP_HP815_4200_Contex_R22.pdf')
    assert hashlib.sha256(p.read_bytes()).hexdigest()=='e1deb72563d29aceabcabddbd17ba9a03df8282dfdcb5aa39266ebd567f52420'
    with fitz.open(p) as doc:
        pg=doc[0]
        old=pg.read_contents()
        assert old.count(ORIG)==1 and old.count(b'R22')==3
        new=old.replace(ORIG,NOVO).replace(b'R22',b'R24')
        doc.update_stream(pg.get_contents()[0],new)
        doc.set_metadata(dict(doc.metadata,title=doc.metadata['title'].replace('R22','R24')))
        doc.save(R24,deflate=True,no_new_id=True)
    with fitz.open(R24) as doc:
        assert doc[0].read_contents()==new
    print(R24,hashlib.sha256(R24.read_bytes()).hexdigest())
if __name__=='__main__':
    gerar()
