"""Compacta registros locais produzidos por medir27.py e historico.py."""
import csv,json,math
from pathlib import Path
here=Path(__file__).resolve().parent
def linhas(name):
    for row in (here/name).read_text().splitlines():
        yield json.loads(row)
def salvar(name,head,rows):
    with (here/name).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(head.split())
        w.writerows(rows)
out=[]; ref={}
for c,steps,t,h,serie,final in linhas('dados.tmp'):
    raw=[v[3] for v in t if v[:2]==['focus','0x1000f354']]
    corte=[v[3] for v in t if v[:2]==['focus','0x1000f50c']]
    assert all(v[4]==.7 and v[2]==0 for v in t if v[0]=='focus')
    assert corte==[min(.85,v) for v in raw]
    assert [v[1:] for v in t if v[0]=='focus_next']==([[44,1,0],[45,1,0]] if raw else [])
    assert all(z[:3]==c[1:4] for z in serie)
    codes=[v[3] for v in t if v[0]=='verdict']
    ref[c[0]]=h,raw
    out.append([*c,len(serie),final[-1],steps[-1],*codes,*(['',''] if not codes else []),' '.join(map(str,raw)),h])
salvar('passos.csv','caso dx_A dy_A t_A sinal_B passo inicio quadros44 final etapa A B medias44_45 sha256_sinais',out)
aud=[]
for n,h,reg in linhas('pos.tmp'):
    assert h==ref[n][0]
    bal=[];prev=None
    for step,num,den,end,length,before,after in reg:
        if step not in (15,44,45):continue
        if prev is None:assert before==[-.0001]*10
        else:assert before==prev
        prev=after
        ins=min(.1,num/den) if den<30 else num/den
        assert after==([ins]*10 if before[1]<0 else before[1:]+[ins])
        mean=math.fsum(after)*.1
        aud.append([n,step,num,den,end,length,ins,mean])
        if step!=15:bal.append(mean)
    assert len(bal)==2*len(ref[n][1])
    assert all(math.isclose(a,b,abs_tol=1e-12) for a,b in zip(bal[1::2],ref[n][1]))
salvar('media.csv','caso etapa minimo maximo fim_maximo comprimento_maximo amostra media',aud)
