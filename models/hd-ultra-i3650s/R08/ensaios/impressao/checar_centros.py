"""Repete a conferência dos 290 centros com a R08 e a prova A4 da R07."""
from pathlib import Path
import sys, argparse, tempfile, subprocess, shutil
cli=argparse.ArgumentParser(description=__doc__)
cli.add_argument('saida',type=Path)
cli.add_argument('--modelo',type=Path,default=Path(__file__).resolve().parents[3])
a=cli.parse_args()
r=a.modelo.resolve()/'R07'
sys.path.insert(0,str(r/'medicao'))
import centros as c
a.saida.mkdir(exist_ok=True, parents=True)
with tempfile.TemporaryDirectory() as d:
    pasta=Path(d)/'folhas'
    pasta.mkdir()
    for f in [next((r/'folhas').glob('*A4*pdf')),r.parent/'R08'/'CAMP_HD_Ultra_Full_Calibration_R08.pdf']:
        shutil.copyfile(f,pasta/f.name)
    c.raiz=Path(d)
    c.gerar(a.saida/'centros_mm.csv')
    assert (a.saida/'centros_mm.csv').read_bytes()==(r/'medicao'/'centros.csv').read_bytes()
    assert (a.saida/'rip.csv').read_bytes()==(r/'p8000'/'rip.csv').read_bytes()
with (a.saida/'autotestes.txt').open('w') as out:
    for grupo in ['medicao','diagnostico']:
        subprocess.run([sys.executable,'-B',r/grupo/'autoteste.py'],stdout=out,check=True)
    print('Os 290 centros e as 144 linhas da trama coincidiram com os da R07.',file=out)
