"""Bateria complementar R03. Grava só na pasta de saída nova.
Sem --tiff omite o ensaio com original e as comparações que exigem a digitalização.
"""
import argparse
import json
import subprocess
import sys
from tempfile import TemporaryDirectory
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT/'testes'))
from geometria import abrir

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('it8',type=Path)
    cli.add_argument('--tiff',type=Path)
    cli.add_argument('--saida',type=Path,default=Path('ensaio_complementar'))
    cli.add_argument('--lcms',action='store_true')
    opt=cli.add_mutually_exclusive_group()
    opt.add_argument('--baixar-vetores',action='store_true')
    opt.add_argument('--vetores',type=Path)
    a=cli.parse_args()
    dest=a.saida.resolve()
    dest.mkdir(parents=True,exist_ok=False)
    it8=a.it8.resolve()
    pdf,=ROOT.glob('*Full_Calibration*.pdf')
    def run(script,*args):
        print(script,flush=True)
        subprocess.run([sys.executable,'-B',str(HERE/script),*map(str,args)],cwd=ROOT,
                       check=True,stdout=subprocess.DEVNULL)
    opts=['--saida',dest]
    vet=['--baixar-vetores'] if a.baixar_vetores else (['--vetores',a.vetores.resolve()] if a.vetores else [])
    run('cor00.py',it8,pdf,'--json',dest/'cor00.json',*vet)
    run('teste_cor00.py',it8,pdf,'--json',dest/'teste_cor00.json',*(['--lcms'] if a.lcms else []))
    run('cabecalho.py',*opts)
    with TemporaryDirectory() as temp:
        binario=[]
        if a.tiff:
            im=abrir(a.tiff.resolve(),temp)
            path=Path(im.filename)
            del im
            binario=['--tiff',path]
            run('zigue.py',path,*opts)
            run('sensibilidade_zigue.py',path,*opts)
        run('emendas.py',*binario,*opts)
    run('janela.py','--teste-tiff',*opts)
    run('ensaiar_localizador.py',*(['--tiff',a.tiff.resolve()] if a.tiff else []),*opts)
    iguais={}
    for arquivo in sorted(dest.iterdir()):
        arq=arquivo.name
        if not a.tiff and arq.startswith(('emendas','localizador')):
            continue
        if (arq=='cor00.json' and not vet) or (arq=='teste_cor00.json' and not a.lcms):
            continue
        iguais[arq]=(HERE/arq).read_bytes()==arquivo.read_bytes()
    if a.tiff and vet and a.lcms and len(iguais)!=11:
        raise ValueError('Contagem de saídas divergente.')
    registro=dict(tiff=bool(a.tiff),referencias_externas=bool(vet),lcms=a.lcms,
                  iguais_byte_a_byte=iguais)
    (dest/'repeticao_complementar.json').write_text(json.dumps(registro,indent=2)+'\n')
    print(registro)
    if not all(iguais.values()):
        raise SystemExit('Há diferenças. Examine os resultados e as versões das dependências.')
if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Este programa requer as asserções ativas.')
    main()
