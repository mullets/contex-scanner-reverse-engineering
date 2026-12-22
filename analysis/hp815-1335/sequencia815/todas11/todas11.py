"""Rodada independente das três provas no controlador de emenda 02885."""
import sys, csv, hashlib, json, gzip, base64
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import fitz
from scipy.ndimage import rotate, gaussian_filter

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'serie11'))
from continuar11 import project
from sim11 import pair,simulate
folhas={'R24':('../alvo/CAMP_HP815_4200_Contex_R24.pdf','aac64ad8245aef630ee2dbbcbf2d4db0b5b9c59af5634afeaf98647dbec6ba23'),
        'R03':('../CAMP_HP815_Ajuste_Optico_R03.pdf','0d46d354f050f8475ec1d3fabe2166937d50f000f84e04525ff8a30b46faa44c'),
        'R01':('../CAMP_HP815_Foco_R01.pdf','85141b9762e13de557f55a46f309d8a14af2132cebcc54137d56b572e5320049')}
ev=json.loads(gzip.decompress(base64.b64decode(Path('../serie27/evidencia.json.gz.b64').read_bytes())))
def rodar(job):
    folha,d,caso=job
    path,h=folhas[folha]
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==h
    with fitz.open(path) as doc:
        z=pair(doc,d)
    if caso=='reserva': z[0][:]=255
    if caso in ('inclinacao','combinado'):
        z=[rotate(a,.15,reshape=False,order=1,cval=255) for a in z]
    if caso in ('desfoque','combinado'):
        z=[gaussian_filter(a,d*.14/25.4) for a in z]
    render=None
    modelo=0
    if caso.startswith('fino'):
        geom=ev[caso+'_B']['depois']
        original=z
        z=[project(a,geom,d) for a in original]
        modelo=3
        def render(second,x,y):
            if x or y:return project(original[second],geom,d,x,y)
            return z[second].copy()
    t,c,envios,log=simulate(d,z,0,0,min(modelo,2),4,render)
    pc,l,r,dy,av,ad,e,again=t[-1]
    valido=pc=='0x1ace' and '0x765d' not in log
    ok=valido and l>=2 and r>=2 and abs(dy)<=1 and abs(e)<=.75 and not again
    assert len(c)==log.count('0x7160')
    return [folha,d,caso,modelo,pc,len(t),int('0x1cdd' in log),l,r,dy if valido else '',e if valido else '',again if valido else '',int(ok),str(c),str(envios)]
if __name__=='__main__':
    ppis=(200,300,400,421,600)
    jobs=[(s,d,'nominal') for d in ppis for s in folhas]
    jobs += [('R24',d,k) for d in ppis for k in ('reserva','desfoque','inclinacao','combinado')]
    jobs += [(s,d,'fino'+k) for d in ppis for k in ('pp','pn','np','nn') for s in folhas]
    with ProcessPoolExecutor(4) as pool,open('todas11.csv','w',newline='') as f:
        w=csv.writer(f)
        w.writerow('folha ppi caso modelo pc tentativas reserva A B erroY residuo repetir criterio capturas comandos'.split())
        for linha in pool.map(rodar,jobs):
            w.writerow(linha)
            f.flush()
