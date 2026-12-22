"""Medições das duas referências de enquadramento. Os arquivos de entrada ficam intactos.
Uso: python medir.py geral.webp detalhe.webp saida
Dependências: Pillow, numpy e scipy.
"""
import sys,csv,json
from pathlib import Path
from PIL import Image
import numpy as np
from scipy.ndimage import map_coordinates
from scipy.optimize import minimize_scalar
def read(src, shape):
    a=np.asarray(Image.open(src).convert('RGB')).astype(float)
    if a.shape[:2]!=shape: raise ValueError(f'Resolução incorreta em {src}. Esperado {shape[::-1]}.')
    return a
def centro(a):
    w=np.maximum(0,221-a)
    return (np.arange(len(w))+.5)@w/w.sum()
def periodo(a,lo,hi):
    a=a-a.mean(axis=1,keepdims=True)
    x=np.arange(a.shape[1])
    def energia(d):
        return -np.abs((a*np.exp(2j*np.pi*x/d)).sum(1)).mean()
    p=np.linspace(lo,hi,81)
    j=np.argmin([energia(d) for d in p])
    return minimize_scalar(energia,bounds=(p[max(0,j-1)],p[min(len(p)-1,j+1)]),method='bounded').x
def main(foto,detalhe,dest):
    out=Path(dest);out.mkdir(exist_ok=True,parents=True)
    a=read(foto,(709,1536));b=read(detalhe,(1536,709))
    f=a.mean(2);d=b.mean(2)
    mm=np.arange(10,1101,10)
    obs=np.array([101+int(m*1.2)-3+centro(f[546:553,int(m*1.2)+98:int(m*1.2)+104].mean(0)) for m in mm])
    sx,base=np.polyfit(mm,obs,1)
    mm2=np.arange(550,701,10)
    tx=np.rint(35+4.46*(mm2-550)).astype(int)
    obs2=np.array([x-3+centro(d[928:951,x-3:x+4].mean(0)) for x in tx])
    sd,offset=np.polyfit(mm2,obs2,1)
    with (out/'regua.csv').open('w',newline='') as fp:
        c=csv.writer(fp);c.writerow(('observacao','nominal_mm','centro_px','residuo_mm'))
        for tag,ns,z,sc,o in [('geral',mm,obs,sx,base),('detalhe',mm2,obs2,sd,offset)]:
            for n,t in zip(ns,z):c.writerow((tag,n,round(t,4),round((t-o)/sc-n,4)))
    y,x=np.mgrid[:20,:40]
    pix=map_coordinates(f,[77.634+(y+.5)*1.78785-.5,1247.388+(x+.5)*1.7952-.5],order=1)
    array=(pix<123).astype(int)
    txt=[''.join(map(str,row)) for row in array]
    nome=''.join(chr(int(z[28:36],2)) for z in txt[2:10]).strip()
    assert nome=='R220702' and array.sum()==267
    (out/'marcador.txt').write_text('\n'.join(txt)+'\n',encoding='ascii')
    with (out/'campos.csv').open('w',newline='') as p:
        w=csv.writer(p);w.writerow(['linha_base_1','lado','palavra_hex','controle','hipotese_contagem','coincide'])
        for i,line in enumerate(txt[2:18],3):
            for st in [0,20]:
                word=line[st:st+16];cnt=max(0,word.count('1')-1)
                got=int(line[st+16:st+20],2)
                w.writerow([i,'E' if st==0 else 'D',f'{int(word,2):04X}',got,cnt,int(cnt==got)])
                assert got==cnt
    diag=periodo(d[975:1060],12,13.2)
    lower=periodo(d[1113:1220],21.5,23.2)
    pr=d.mean(1)
    def boundary(i):
        z=np.abs(np.diff(pr[i-4:i+4]))
        return i-4+(np.arange(1,8)@z)/z.sum()
    dados={'regua_geral_px_mm':sx,'regua_geral_intercepto_px':base,'regua_geral_residuo_RMS_mm':float(np.std((obs-base)/sx-mm)),
        'regua_detalhe_px_mm':sd,'regua_detalhe_intercepto_px':offset,'regua_detalhe_residuo_RMS_mm':float(np.std((obs2-offset)/sd-mm2)),
        'largura_visivel_est_mm':1332.5/sx,'altura_visivel_est_mm':709/sx,
        'faixa_preta_altura_mm':(boundary(653)-boundary(251))/sd,'cinza_altura_mm':(boundary(866)-boundary(753))/sd,
        'diagonal_passo_horizontal_mm':diag/sd,'diagonal_passo_normal_mm':diag/(sd*2**.5),
        'inferior_passo_mm':lower/sd,'modulo_estimado_x_mm':1.7952/sx,'modulo_estimado_y_mm':1.78785/sx,
        'celulas_pretas':int(array.sum()),'lote':nome,'preto_mais_claro':float(pix[array==1].max()),'branco_mais_escuro':float(pix[array==0].min())}
    (out/'medidas.json').write_text(json.dumps(dados,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps(dados,indent=2))
if __name__=='__main__':main(*sys.argv[1:])
