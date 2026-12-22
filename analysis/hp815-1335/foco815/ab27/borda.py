"""Controle independente em pixels da R01 projetada em A, na transição da margem."""
from medir27 import b,here,csv
def extremos(a):
    altos=[];baixos=[]
    for i in range(923,1200):
        if len(altos)==len(baixos)==30:
            alto=sorted(altos,reverse=True)[7]
            baixo=sorted(baixos)[7]
            return [i,alto,baixo,alto-baixo,altos.count(195)]
        if a[i]>=max(a[i-1],a[i+1]) and len(altos)<30:altos.append(a[i])
        if a[i]<=min(a[i-1],a[i+1]) and len(baixos)<30:baixos.append(a[i])
def ensaio():
    for s in (.10,.09,.08,.07,.06,.05):
        for d in (+.3,0,-.30):
            a=b.line([[d,.50,.60,1,s],[.30,.50,.60,1,.1]],b.r01)[:,0].astype(int)
            yield [s,d,*extremos(a)]
if __name__=='__main__':
    with (here/'borda.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('sigma dx_A fim alto8 baixo8 contraste picos_brancos'.split())
        w.writerows(ensaio())
