"""Validação do PDF final e do leitor. Requer Python 3.10 ou mais recente."""
from pathlib import Path
from tempfile import TemporaryDirectory

from contextlib import redirect_stdout
import argparse
import csv
import hashlib
import io
import re
import sys
from xml.etree import ElementTree as ET
from urllib.request import urlopen

import numpy as np
import pymupdf as fitz
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'fonte'))
from ler_folha import ler_campos, matriz_referencia, REFERENCIA
from folha import URL, SHA, NAME
from conferir_cor import comparar


def test(raw):
    assert hashlib.sha256(raw).hexdigest() == SHA
    samples = raw.decode('ascii').split('BEGIN_DATA\r\n')[1].split('END_DATA')[0]
    labs = {r[0]:tuple(map(float, r[4:7])) for r in map(str.split, samples.splitlines()) if r}
    file = ROOT/(NAME+'.pdf')
    doc = fitz.open(file)
    page = doc[0]
    mm = 72/25.4
    assert len(doc) == 1 and not page.get_images()
    assert np.allclose([page.rect.width/mm,page.rect.height/mm],[1105,593],atol=.001,rtol=0)
    pdf = PdfReader(file)
    assert pdf.trailer['/Root']['/ViewerPreferences']['/PrintScaling']=='/None'
    cs = pdf.pages[0]['/Resources']['/ColorSpace']['/Lab8']
    assert cs[0]=='/Lab' and list(map(float,cs[1]['/WhitePoint']))==[.9642,1,.8249]
    print('PDF vetorial, 1 página, 1105 × 593 mm, escala automática desabilitada.')
    ops = page.read_contents().decode('latin1')
    blocks = re.findall(r'%CAMP_(\w+)\s+/Lab8 cs ([0-9. -]+) scn\s+([0-9. -]+) re f',ops)
    assert len(blocks)==290
    values = {k:tuple(map(float,v.split())) for k,v,p in blocks}
    assert values.pop('W')==(95.4,-.5,2.3) and values.pop('B')==(24.,0.,-.8)
    assert len(labs)==288 and values==labs
    with (ROOT/'dados'/'posicoes.csv').open(encoding='utf-8') as f:
        centers = {r[0]:tuple(map(float,r[1:])) for r in list(csv.reader(f))[1:]}
    for k,v,p in blocks:
        x,y,w,h=map(float,p.split())
        if k in labs:
            assert centers[k]==(x+w/2,593-y-h/2,w,h)
        else:
            assert w==1105 and h==90
    print('IT8 R220702, 288/288 amostras Lab D50 e 288 centros conferidos. Branco e preto conferidos.')
    svg=ET.parse(ROOT/(NAME+'.svg')).getroot()
    assert (svg.attrib['width'],svg.attrib['height'])==('1105mm','593mm')
    assert set(labs).issubset(t.attrib.get('id') for t in svg.iter())
    ref=matriz_referencia(REFERENCIA)
    assert ref.sum()==267 and ref.size==800
    assert ''.join(chr(int(''.join(map(str,t[28:36].astype(int))),2)) for t in ref[2:10])=='R220702 '
    def read_zone(dpi,rect):
        area=fitz.Rect(*(mm*np.array(rect)))
        pix=page.get_pixmap(dpi=dpi,clip=area,colorspace=fitz.csGRAY,alpha=False)
        return pix,np.frombuffer(pix.samples,dtype='uint8').reshape(pix.height,pix.width)
    for dpi in (150,200,300,600):
        pix,im=read_zone(dpi,[954,63,1017,96])
        yy,xx=np.mgrid[:20,:40]
        x=((955.5+(xx+.5)*1.5)*dpi/25.4).astype(int)-pix.x
        y=((64.5+(yy+.5)*1.5)*dpi/25.4).astype(int)-pix.y
        bits=im[y,x]<128
        assert np.array_equal(bits,ref)
        with redirect_stdout(io.StringIO()):
            assert ler_campos(bits)==0
        print(f'Marcador a {dpi} ppi, 800/800 módulos e 32/32 controles.')
    changed=ref.copy()
    changed[3,2]=~changed[3,2]
    with redirect_stdout(io.StringIO()):
        assert ler_campos(changed)==1
    print('Controle negativo com um bit alterado, 1 divergência detectada.')
    pix,im=read_zone(600,[98,456,1102,456.9])
    def mids(line):
        edges=np.flatnonzero(np.diff(np.r_[False,line,False])).reshape(-1,2)
        return edges.mean(axis=1)
    xs=(mids(im[len(im)//2]<128)+pix.x)*25.4/600
    assert len(xs)==101 and np.max(abs(xs-np.arange(100,1101,10)))<.05
    print(f'Distância renderizada de 10 a 110 cm a 600 ppi, {xs[-1]-xs[0]:.3f} mm.')
    pix,im=read_zone(1200,[100,425,405,425.3])
    xs=mids(im[6]<128)
    pitch=np.median(np.diff(xs))*25.4/1200
    mean=np.polyfit(np.arange(len(xs)),xs,1)[0]*25.4/1200
    assert abs(mean-.3048)<.0001 and .29<pitch<.32
    print(f'Trama vertical a 1200 ppi, passo médio de {mean:.4f} mm.')
    with TemporaryDirectory() as folder:
        temp = Path(folder)
        it8 = temp/'teste.it8'
        it8.write_bytes(raw)
        csvfile = temp/'medicao.csv'
        with csvfile.open('w',newline='') as out:
            writer=csv.writer(out)
            writer.writerow(['ID','L','a','b'])
            for tag,lab in labs.items():
                writer.writerow([tag]+list(lab if tag!='A1' else (23.58,16,6.57)))
            writer.writerows([['W',95.4,-.5,2.3],['B',24.,0.,-.8]])
        desvios=comparar(it8,csvfile,io.StringIO())
        assert len(desvios)==288 and abs(desvios['A1']-5)<1e-9 and sum(desvios.values())==desvios['A1']
    print('Leituras simuladas, erro conhecido em A1 recuperado como ΔE76 = 5.')
    print('Aprovação digital. Sem ensaio físico, espectrofotometria ou execução do WIDEsystem.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Execute sem -O para ativar as verificações.')
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument('it8',nargs='?',type=Path)
    group.add_argument('--baixar',action='store_true')
    args=parser.parse_args()
    if args.baixar:
        with urlopen(URL,timeout=30) as response:
            test(response.read(100000))
    else:
        test(args.it8.read_bytes())
