"""Comparação auxiliar em baixa resolução. Nenhum pixel da entrada é salvo."""
from pathlib import Path
import argparse
import json

from scipy import ndimage
from localizar import HERE,load,matrix,locate

def comparar(path):
    a,k=load(path)
    if k>1 or a.size>1500000:
        raise ValueError('Use o localizador convencional para digitalizações maiores.')
    ref=matrix(HERE.parent)
    cenarios=[{'escala':1,'ordem':0,**locate(a,ref)}]
    for s in (2,3):
        for ordem in (1,3):
            # Varia a malha de amostragem numericamente. Não acrescenta detalhe óptico.
            z=ndimage.zoom(a,s,order=ordem,mode='nearest',grid_mode=True)
            cenarios.append({'escala':s,'ordem':ordem,**locate(z,ref,1/s)})
    n=sum(r.get('diferentes')==0 for r in cenarios[1:])
    return dict(largura=a.shape[1],altura=a.shape[0],variantes_sem_diferenca=n,
                apenas_diagnostico=True,ensaios=cenarios)

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('geral',type=Path)
    cli.add_argument('detalhe',type=Path)
    cli.add_argument('--saida',type=Path,default=HERE)
    args=cli.parse_args()
    dados=dict(geral=comparar(args.geral),detalhe=comparar(args.detalhe))
    args.saida.mkdir(parents=True,exist_ok=True)
    (args.saida/'foto.json').write_text(json.dumps(dados,indent=2,ensure_ascii=False)+'\n')
    print({k:v['variantes_sem_diferenca'] for k,v in dados.items()})
