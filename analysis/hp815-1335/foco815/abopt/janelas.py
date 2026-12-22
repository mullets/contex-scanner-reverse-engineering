"""Mede os blocos de contraste de AB, sem alterar os sinais ou a seleção de janelas pela DLL."""
import auditoria as a
import csv
import numpy as np
from auditoria import hp
def blocos():
    hist=[]
    def guardar(u,*args):
        sp=u.reg_read(hp.UC_X86_REG_ESP)
        hist.append((hp.get(sp+0x2c),u.reg_read(hp.UC_X86_REG_EBX),u.reg_read(hp.UC_X86_REG_ESI)))
    hp.u.hook_add(hp.UC_HOOK_CODE,guardar,None,begin=0x110590d2,end=0x110590d2)
    with (a.DIR/'janelas.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('sigma_A metodo ppi lado inicio fim_exclusivo x_min_mm x_max_mm contraste n_diferencas_continuo erro_abs_medio erro_max'.split())
        for sigma in (.06,.05):
            g=[v.copy() for v in a.GEO]
            g[0][4]=sigma
            ref=a.c.linha(g)
            for modo,dpi in [('MuPDF',1200),('area',1200),('MuPDF',4800),('area',9600),('CDF',0)]:
                hist.clear()
                z=a.construir(g,modo,dpi,0,1,0)
                ret,bordas,avisos=hp.focus(z,True)
                hp.verify()
                assert ret==1
                last=[v for v in hist if v[1]<10680][-1]
                first=[v for v in hist if v[0]>=10680][0]
                for j,(ini,fim,valor) in enumerate((last,first)):
                    assert valor==hp.get(hp.o+(0x40 if j==0 else 0x58))
                    x,_=a.c.xy(j,g[j])
                    x=x[ini-10680*j:fim-10680*j]
                    err=np.abs(z[ini:fim].astype(float)-ref[ini:fim])
                    w.writerow([sigma,modo,dpi,'AB'[j],ini,fim,round(x.min(),5),round(x.max(),5),valor,np.count_nonzero(err),round(np.mean(err),6),int(err.max())])

def bordas():
    # A máscara de B começa em 11646 no kit9. Variar a primeira amostra útil em cópias.
    with (a.DIR/'bordas.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('sigma_A delta_px inicio_util_B borda_DLL_B ultimo_A primeiro_B AB decisao'.split())
        for sigma in (.06,.05):
            g=[v.copy() for v in a.GEO]
            g[0][4]=sigma
            full=a.c.perfil(g)
            for delta in range(-5,6):
                z=full.copy()
                z[:676]=z[9714:11646+delta]=z[20684:]=0
                ret,b,msg=hp.focus(z,True)
                hp.verify()
                assert ret==1
                v,d=next((v,d) for k,v,d in msg if k=='AB')
                w.writerow([sigma,delta,11646+delta,b[2],hp.get(hp.o+0x40),hp.get(hp.o+0x58),round(v,8),d])

if __name__=='__main__':
    bordas()
    blocos()
