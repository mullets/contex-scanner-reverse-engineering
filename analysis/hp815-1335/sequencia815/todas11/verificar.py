from pathlib import Path
import csv
base=Path(__file__).resolve().parent
def ler(nome):
    with (base/nome).open(newline='') as f:
        return list(csv.DictReader(f))
a=ler('todas11.csv')
b=ler('inclinacao11.csv')
assert len(a)==len({(r['folha'],r['ppi'],r['caso']) for r in a})==95
assert len(b)==len({(r['angulo'],r['ppi'],r['modelo']) for r in b})==40
for r in a+b:
    if r.get('folha','R24')!='R24':
        assert r['pc']=='0x1d0a' and r['reserva']=='1' and r['criterio']=='0'
        continue
    assert r['pc']=='0x1ace' and r['A']==r['B']==('2' if r.get('caso')=='reserva' else '3')
    ok=abs(float(r['erroY']))<=1 and abs(float(r['residuo']))<=.75 and r['repetir']=='0'
    assert int(r['criterio'])==int(ok)
    assert (not ok)==(r['ppi']=='600' and (r.get('caso')=='inclinacao' or r.get('angulo')=='0.15'))
assert sum(int(r['criterio']) for r in a)==44
assert sum(int(r['criterio']) for r in b)==38
p=[r for r in a if r['modelo']=='3' and r['folha']=='R24']
assert len(p)==20 and all(r['criterio']=='1' for r in p)
print('95 casos de junção e controles e 40 verificações de ângulo conferidos.')
