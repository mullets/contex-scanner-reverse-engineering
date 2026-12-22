from ensaio import *
def ver(args):
 n,lab,g=args
 tag=projetar_luz(PDF,200,g,1,[0,0,0],'srgb')(1)
 s=Memoria();s.abrir()
 pgs,tam=pagina(38,0)
 c1=s.r(s.dev+0x1c8);s.write(c1,pgs[0xc1])
 reg=identificar(s,tag,200)
 assert s.r(G+0x1520)==1600
 return n+lab,dict(**reg,pdf=sha(PDF.read_bytes()),tag=sha(tag.tobytes()),geometria=g)
if __name__=='__main__':
 with ProcessPoolExecutor(3) as pool:
  r=dict(pool.map(ver,[(n,lab,st['final']) for n in ('050','100') for lab,st in abrir_json('../comum/kit27/direto'+n).items()]))
 print(L,[r[k]['classe'] for k in r])
 (OUT/'marcas.json').write_text(json.dumps(r,indent=2)+'\n')

