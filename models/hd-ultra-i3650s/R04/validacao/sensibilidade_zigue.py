"""Compara limiares no traço do zigue-zague. O ajuste inicial das barras é fixo."""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import numpy as np
import pymupdf as fitz
from zigue import abrir,render,regiao,metric,ROOT

def main():
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('referencia',type=Path)
    cli.add_argument('--pdf',type=Path)
    cli.add_argument('--saida',type=Path,default=Path.cwd())
    args=cli.parse_args()
    pdf=args.pdf or sorted(ROOT.glob('CAMP_HD_Ultra_Full_Calibration_R*.pdf'))[-1]
    args.saida.mkdir(parents=True,exist_ok=True)
    dados={'pdf':pdf.name,'limiar_eixos':138,'ensaios':[]}
    def run(a,ppi,name):
        for th in [110,138,165]:
            rows=regiao(a,ppi,name,th)
            q=metric(rows)
            m=dict(origem=name,limiar=th,n=len(rows))
            for col in ['periodo_mm','fase_y_mm','largura_barra_mm','largura_interna_mm','vao_minimo_mm']:
                m['mediana_'+col]=round(float(np.median([r[col] for r in rows])),6)
            for col in ['quebras_de_fase','celulas_com_toque','celulas_com_falha','celulas_com_componentes_diferentes_de_3']:
                m[col]=q[col]
            m['celulas_com_componentes_extras_ou_ausentes']=[r['celula'] for r in rows if r['componentes_grandes']!=3]
            dados['ensaios'].append(m)
    with TemporaryDirectory() as tmp:
        ref=abrir(args.referencia,tmp)
        run(ref[int(492*600/25.4):int(527*600/25.4)],600,'TIFF600')
        del ref
    with fitz.open(pdf) as doc:
        for ppi in [600,1200]:
            run(render(doc,ppi),ppi,'PDF'+str(ppi))
    (args.saida/'sensibilidade_zigue.json').write_text(json.dumps(dados,ensure_ascii=False,indent=2)+'\n',encoding='utf8')

if __name__=='__main__':
    main()
