"""Verifica o trecho comum sem DLL. Com --comparar registra hashes contra uma pasta M02."""
import csv,hashlib,json,subprocess,sys
from pathlib import Path
if not __debug__:raise RuntimeError('Ativar asserções.')
root=Path(__file__).resolve().parent
pastas=('primeiro','replica','kit27','kit9')
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def saidas(p):
    return sorted(q.relative_to(p) for d in pastas for q in (p/d).iterdir() if q.suffix in ('.json','.csv'))
def tab(p):
    with p.open(encoding='utf8') as f:return list(csv.DictReader(f))
def conferir():
    for item in ['replica/conferir.py','primeiro/conferir.py','kit27/conferir.py','kit9/verificar.py']:
        subprocess.run([sys.executable,'-B',str(root/item)],check=True)
    caminhos=saidas(root)
    assert len(caminhos)==32
    rel=root/'comparacao.csv'
    if len(sys.argv)>1:
        if len(sys.argv)!=3 or sys.argv[1]!='--comparar':raise RuntimeError('Uso: python conferir_comum.py [--comparar pasta_M02]')
        ref=Path(sys.argv[2]).resolve()
        assert ref!=root and caminhos==saidas(ref)
        registros=[]
        for f in caminhos:
            a,b=root/f,ref/f
            assert not a.is_symlink() and not a.samefile(b) and a.read_bytes()==b.read_bytes(),f
            registros.append([str(f),a.stat().st_size,sha(a),sha(b)])
        with rel.open('w',newline='',encoding='utf8') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow(['arquivo','bytes','sha256_novo','sha256_m02'])
            w.writerows(registros)
    dados=tab(rel)
    assert [r['arquivo'] for r in dados]==list(map(str,caminhos))
    for r in dados:
        p=root/r['arquivo']
        assert p.stat().st_size==int(r['bytes'])
        assert r['sha256_m02']==r['sha256_novo']==sha(p),p
    for r in json.loads((root/'primeiro/insumos.json').read_text()):
        if (root.parent/'kit'/r).exists():
            assert sha(root.parent/'kit'/r)==json.loads((root/'primeiro/insumos.json').read_text())[r]['sha256']
    for s in ('050','100'):
        p=root/'kit27'/('direto'+s+'.json')
        for caso,r in json.loads(p.read_text()).items():
            assert r['ok']
            a=[q for q in tab(root/'kit9/leituras.csv') if q['serie']==s and q['caso']==caso and q['fase']=='final' and q['cenario']=='diagnostico']
            assert len(a)==1 and json.loads(a[0]['geometria'])==r['final']
        print(p.name,sha(p))
    print('32 resultados idênticos ao M02 em bytes e SHA-256. A sequência comum termina depois do 9 e 10 finais.')
if __name__=='__main__':conferir()
