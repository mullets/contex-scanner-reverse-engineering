"""Controles de integridade, medições simuladas e checagem de escala de impressão."""
import csv
import json
import io
import sys
import argparse
import hashlib
import contextlib
import subprocess
import tempfile
import shutil
from pathlib import Path
import pymupdf
import numpy as np
from pypdf import PdfReader
from pypdf.generic import ContentStream

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'fonte'))
from conferir_cor import comparar
from folha import read_it8, WHITE, BLACK


def check(args):
    file,=ROOT.glob('*Full_Calibration*.pdf')
    raw=args.it8.read_bytes()
    lab=read_it8(raw)
    lab.update(W=WHITE,B=BLACK)
    tests=[]
    def ok(label,valid):
        if not valid:
            raise AssertionError(label)
        tests.append(label)
    def reject(label,fn):
        try:
            fn()
        except ValueError:
            tests.append(label)
        else:
            raise AssertionError(label)
    pdf=PdfReader(file,strict=True)
    p=pdf.pages[0]
    ok('PDF tem página única e sem rotação',len(pdf.pages)==1 and p.rotation==0)
    ok('PDF sem criptografia',not pdf.is_encrypted)
    ok('Caixas de página coincidentes',p.mediabox==p.cropbox==p.trimbox==p.bleedbox)
    ok('Sem ações de abertura, dados anexos ou anotações',
       not any(n in pdf.root_object for n in ['/OpenAction','/AA']) and not pdf.attachments and not p.get('/Annots'))
    with pymupdf.open(file) as d:
        page=d[0]
        ok('Duas fontes incorporadas',len(page.get_fonts())==2 and all(d.extract_font(f[0])[3] for f in page.get_fonts()))
        ok('Rótulos de peça e lote presentes',all(x in page.get_text() for x in ['R220702','180119','6779G014','PROVA SEM VALIDACAO']))
        ok('Área vetorial sem imagens raster',not page.get_images())
        ok('Todos os textos dentro da página',all(page.rect.contains(pymupdf.Rect(*w[:4])) for w in page.get_text('words')))
    color=[]
    cs=b''
    for operands,operator in ContentStream(p.get_contents(),pdf).operations:
        if operator==b'cs': cs=operands[0]
        if operator in (b'k',b'rg',b'g'): cs=None
        if operator==b'scn' and cs=='/Lab8': color.append(tuple(map(float,operands)))
    names=[a+str(j) for a in 'ABCDEFGHIJKL' for j in range(1,23)]+['GS'+str(j) for j in range(24)]+['W','B']
    ok('290 referências Lab na ordem dos operadores PDF sem depender de comentários',
       color==[lab[tag] for tag in names])
    reject('Tabela IT8 vazia recusada',lambda:read_it8(b''))
    reject('Outro lote recusado',lambda:read_it8(raw.replace(b'R220702',b'R200120')))
    reject('Tabela de referência truncada recusada',lambda:read_it8(raw[:-10]))
    reject('Uma cor alterada na tabela recusada',lambda:read_it8(raw.replace(b'20.58',b'20.59',1)))
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        it8=tmp/'t.it8'
        it8.write_bytes(raw)
        m=tmp/'medida.csv'
        rows=[[k,*v] for k,v in lab.items()]
        def run(lines,header=None):
            with m.open('w',newline='',encoding='utf-8-sig') as f:
                w=csv.writer(f)
                w.writerow(header or ['ID','L','a','b'])
                w.writerows(lines)
            with contextlib.redirect_stderr(io.StringIO()):
                return comparar(it8,m,io.StringIO())
        ok('Todas as leituras nominais resultam em zero',max(run(rows).values())==0)
        ok('A ordem das linhas do CSV é indiferente',max(run(list(reversed(rows))).values())==0)
        v=[['A1',23.58,16,6.57]]+rows[1:]
        ok('Desvio conhecido ΔE76 de cinco unidades',abs(run(v)['A1']-5)<1e-8)
        for label,data in [
            ('ID ausente',rows[1:]),('Faixa ausente',rows[:-1]),('ID repetido',rows+[rows[0]]),
            ('ID desconhecido',[['M1',0,0,0]]+rows[1:]),('Linha curta',[['A1',1,2]]+rows[1:]),
            ('Coluna excedente',[['A1',1,2,3,4]]+rows[1:]),('Medida vazia',[['A1','',1,2]]+rows[1:]),
            ('L* negativo',[['A1',-.01,1,2]]+rows[1:]),('L* maior que 100',[['A1',100.1,1,2]]+rows[1:]),
            ('NaN',[['A1',5,'nan',2]]+rows[1:]),('Infinito',[['A1',5,2,'inf']]+rows[1:])]:
            reject('Leitura recusada para '+label,lambda:run(data))
        reject('Cabeçalho incompatível recusado',lambda:run(rows,['ID','a','b','L']))
        shutil.copytree(ROOT/'fonte',tmp/'fonte')
        shutil.copytree(ROOT/'dados',tmp/'dados')
        r=tmp/'dados'/'marcador.txt'
        r.write_text(r.read_text().replace('1','0',1))
        ret=subprocess.run([sys.executable,'-B',str(tmp/'fonte/folha.py'),str(it8)],capture_output=True)
        ok('O gerador bloqueia matriz de origem alterada',ret.returncode!=0 and
           'A matriz da folha' in ret.stderr.decode() and not list(tmp.glob('*.pdf')))
    ok('Sem substituição da tabela por um lote incorreto',hashlib.sha256(raw).hexdigest()==
       'a00812548b8dacc2c76e07f77f16383dcc4398e84ea9640c8de602c35fca9163')
    # Efeito de escala uniforme e da expansão ao encaixar a folha.
    sizes=[]
    for pct in [97,98,99,99.5,99.9,100,100.1,100.5,101,102,103]:
        factor=pct/100
        sizes.append(dict(escala_pct=pct,formato_mm=[round(n*factor,3) for n in (1105,593)],
                          regua_mm=round(1000*factor,3),marcador_mm=round(60*factor,3),
                          largura_menor_ou_igual_a_1120=1105*factor<=1120))
    out={'quantidade':len(tests),'controles':tests,'escala':sizes}
    args.saida.mkdir(exist_ok=True,parents=True)
    (args.saida/'controles.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(len(tests),'controles internos concluídos.')

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('it8',type=Path)
    cli.add_argument('--saida',type=Path,default=ROOT/'testes')
    check(cli.parse_args())

