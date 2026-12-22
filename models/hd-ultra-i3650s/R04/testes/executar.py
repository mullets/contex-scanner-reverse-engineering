"""Regressão digital da R04. Saídas em diretório novo. Não comanda nenhum equipamento."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT=Path(__file__).resolve().parents[1]


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('it8',type=Path)
    ap.add_argument('--tiff',type=Path,help='TIFF original da pesquisa, 26322 × 13992')
    ap.add_argument('--saida',type=Path,default=Path('nova_verificacao'))
    args=ap.parse_args()
    it8=args.it8.resolve()
    out=args.saida.resolve()
    out.mkdir(parents=True,exist_ok=False)
    ref=args.tiff.resolve() if args.tiff else None
    pdf,=ROOT.glob('*Full_Calibration*.pdf')
    def run(script,*params,source=ROOT):
        print('Executando',script,flush=True)
        cmd=[sys.executable,'-B',str(source/script)]+[str(v) for v in params]
        x=subprocess.run(cmd,cwd=source,capture_output=True)
        if x.returncode:
            raise RuntimeError(x.stderr.decode(errors='replace')+x.stdout.decode(errors='replace'))
        return x.stdout
    with TemporaryDirectory() as td:
        temp=Path(td)
        for name in ['dados','fonte']:
            shutil.copytree(ROOT/name,temp/name)
        (temp/'testes').mkdir()
        run('fonte/folha.py',it8,source=temp)
        for file in [pdf,pdf.with_suffix('.svg'),ROOT/'dados'/'posicoes.csv']:
            if file.read_bytes()!=(temp/file.relative_to(ROOT)).read_bytes():
                raise ValueError('Regeração não idêntica. Verifique as versões e as fontes instaladas. '+file.name)
        run('fonte/prova_a4.py',source=temp)
        shutil.copy(temp/'testes/prova_a4.json',out)
    (out/'resultado.txt').write_bytes(run('testes/verificar.py',it8))
    run('testes/controles.py',it8,'--saida',out)
    run('testes/negativos_carta.py',it8,pdf,'--saida',out/'negativos_carta.json')
    if ref:
        run('testes/geometria.py',ref,'--saida',out)
        run('testes/carta.py',ref,it8,pdf,'--saida',out/'carta.json')
    run('testes/marcador.py','--saida',out,*(['--tiff',ref] if ref else []))
    run('testes/motores.py',it8,'--saida',out)
    run('testes/trama.py','--saida',out)
    run('testes/setores.py','--saida',out)
    stats=json.loads((out/'motores.json').read_text(encoding='utf-8'))
    assert len(stats['motores'])==15
    assert all(row['cinzas_ordenados'] and row['modulos']==800 for row in stats['motores'])
    assert all(row['contagens_96_128_160']==[3625]*3 for row in
               json.loads((out/'trama.json').read_text(encoding='utf-8')) if row['ppi']==600)
    assert all(sum(n)==3625 for n in json.loads((out/'setores_1200.json').read_text(encoding='utf-8')).values())
    check={item.name: item.read_bytes()==(ROOT/'testes'/item.name).read_bytes() for item in sorted(out.iterdir())
           if (ROOT/'testes'/item.name).is_file() and (ref or item.name!='marcador_resumo.json')}
    detail={'tiff_analisado':bool(ref),'regeracao_pdf_svg_posicoes_identica':True,'iguais_aos_resultados_arquivados':check}
    (out/'repeticao.json').write_text(json.dumps(detail,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(detail)
    if not all(check.values()):
        raise SystemExit('Há diferenças. Confira o ambiente local e os resultados de cada ensaio.')

if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Execute sem -O para ativar as verificações.')
    main()
