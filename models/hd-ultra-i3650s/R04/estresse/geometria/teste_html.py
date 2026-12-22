"""Compara a calculadora HTML com o processamento Python, inclusive a ficha exportada."""
from pathlib import Path
import argparse,csv,json,os,shutil,tempfile
from collections import Counter
import numpy as np
from playwright.sync_api import sync_playwright
from medir import avaliar,ler,DELTA,PARES

def rodar(saida,visual=False):
    saida.mkdir(exist_ok=True,parents=True)
    base=Path(__file__).resolve().parent
    rng=np.random.default_rng(654)
    casos=[]
    for i in range(1200):
        sx,sy=rng.uniform(.976,1.024,2)
        a=rng.uniform(-.026,.026)
        if i%4==0:sx,sy,a=1.,1.,0.
        m=np.linalg.norm(DELTA @ [[sx,0],[sy*np.sin(a),sy*np.cos(a)]],axis=1)
        e=rng.uniform(.03,.41,len(PARES))
        m+=e*rng.uniform(-1,1,len(PARES))
        if i%4==1:m[i%16]+=2.5
        casos.append(np.stack((m,e),axis=1).tolist())
    erros=[];dif=0.;res=Counter()
    with sync_playwright() as pw,tempfile.TemporaryDirectory() as temp:
        br=pw.chromium.launch(headless=True,executable_path=os.getenv('CHROMIUM') or shutil.which('chromium'))
        pg=br.new_page(viewport=dict(width=1280,height=960),offline=True)
        pg.on('pageerror',lambda e:erros.append(str(e)))
        pg.on('request',lambda r:erros.append('HTTP') if r.url.startswith(('http:','https:')) else None)
        pg.goto(next(base.glob('*.html')).as_uri())
        array=pg.evaluate("xs=>xs.map(limites)",casos)
        for dados,js in zip(casos,array,strict=True):
            py=avaliar(dict(zip(PARES,dados)))
            assert py['diagnostico']==js['kind'] and py['pares_afastados_do_nominal']==js['far']
            res[js['kind']]+=1
            if 'x' in js:
                for a,b in [('x','desvio_transversal_pct'),('y','desvio_longitudinal_pct'),('ang','angulo_direita_baixo_graus')]:
                    dif=max(dif,float(np.max(abs(np.subtract(py[b],js[a])))))
        assert dif<1.01e-6,dif
        assert pg.is_disabled('#download')
        pg.fill('#mAD','1000,00');pg.fill('#comum','0,20');pg.click('#aplicar')
        assert pg.input_value('#eBD')=='0,20'
        pg.click('#demo')
        assert '89,8775' in pg.inner_text('#out') and pg.is_disabled('#download')
        if visual:
            pg.screenshot(path=str(saida/'demo.png'),full_page=True)
            pg.pdf(path=str(saida/'impressao.pdf'),format='A4',print_background=True)
        pg.set_viewport_size(dict(width=390,height=820))
        assert pg.evaluate("document.documentElement.scrollWidth<=390")
        if visual:pg.screenshot(path=str(saida/'celular.png'),full_page=True)
        pg.click('#voltar')
        assert pg.input_value('#mAD')=='1000,00' and not pg.input_value('#mBC')
        arq=base/'exemplo_89_9.csv'
        with arq.open() as f:linhas=list(csv.reader(f,delimiter=';'))[1:]
        for k,m,e in linhas:pg.fill('#m'+k,m)
        assert pg.is_enabled('#download')
        with pg.expect_download() as dl:pg.click('#download')
        with dl.value.path().open() as a,arq.open() as b:assert ler(a)==ler(b)
        for invalido in ['','0','-2','nan','1e3','1.000,00','0,2','1;2','1000 mm','1000001']:
            pg.fill('#mAD',invalido)
            assert pg.is_disabled('#download')
        assert not erros,erros
        doc=dict(cromio=br.version,casos=len(casos),mesmo_diagnostico=dict(res),
                 maior_diferenca_limites_sem_arredondar_vs_python=dif,entradas_rejeitadas=10,
                 exportacao_e_releitura=True,largura_tela_px=390,erros_ou_rede=erros)
        (saida/'teste_html.json').write_text(json.dumps(doc,indent=2,ensure_ascii=False)+'\n')
        print(doc)
        br.close()
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--saida',required=True,type=Path)
    p.add_argument('--visual',action='store_true')
    a=p.parse_args()
    rodar(a.saida,a.visual)
