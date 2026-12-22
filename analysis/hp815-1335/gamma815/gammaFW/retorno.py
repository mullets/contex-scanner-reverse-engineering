"""Aplica matrizes quantizadas pelo SM para a R24 às rotinas de configuração do firmware."""
from gamma import *
grupos=list(map(json.loads,(here.parent/'gammaR24'/'acoplada.jsonl').read_text().splitlines()))
assert len(grupos)==12
out=[]
for j in (0,4):
 for k in (1,2):
    matrizes={tuple(sum(t['modos'][k-1]['Q'],[])) for t in grupos}
    assert len(matrizes)==1
    q=matrizes.pop()
    reg=rows[j+k+1].copy()
    assert int(reg['modo'])==k and int(reg['ordem'])==k+2
    reg['WB0107']=struct.pack('>9h',*q).hex()
    r,v=run(reg,'R24',0x4d4f90 if j==0 else 0x4d5008)
    assert list(v)==json.loads((here/'lut.json').read_text())
    r.update(Q=list(q),WB0107=reg['WB0107'])
    out.append(r)
(here/'retorno.json').write_text(json.dumps(out,indent=2)+'\n')
