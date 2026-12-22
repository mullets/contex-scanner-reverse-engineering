"""Início direto do teste 27, sem executar 9/10 antes ou entre as seleções."""
from iniciar import *
def direto(caso):
    n,b=caso
    sinais={'pp':[1,1],'pn':[1,-1],'np':[-1,1],'nn':[-1,-1]}
    pair=[[d*.30,d*.50,d*.60,1,b] for d in sinais[n]]
    inicial=norm(pair)
    registros=[]
    for modo in ['ajuste','releitura']:
        for cam in [0,1]:
            ok,row=etapa(n,pair,cam,modo,modo=='ajuste')
            registros.append(row)
            # Se A informa OK e solicita ajuste de B, selecionar B normalmente.
            # A aceitação final continua a exigir os dois OK em cada releitura.
            if modo=='ajuste' and cam==0 and row[5:9]==[54,'3','0x18a6','0x18a7']:
                continue
            if not ok:break
        if not ok:break
    return n,{'inicial':inicial,'final':norm(pair),'ok':bool(ok)},registros

if __name__=='__main__':
    for b in ((.05,) if '--050' in sys.argv else (.12,.10)):
        with ProcessPoolExecutor(4) as pool:
            dados=list(pool.map(direto,[(n,b) for n in ['pp','pn','np','nn']]))
        suf='%03d'%round(b*1000)
        with (here/f'direto{suf}.csv').open('w') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow('caso modo selecao movimentos ok ultima codigo46 A B passos_zoom erro_inicial48 erro_final48 guia foco leituras etapas antes depois por_etapa sha256_sinais'.split())
            for _,_,linhas in dados:w.writerows(linhas)
        (here/f'direto{suf}.json').write_text(json.dumps({n:d for n,d,_ in dados},indent=2)+'\n')
