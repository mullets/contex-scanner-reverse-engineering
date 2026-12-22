"""Comparação de representações da R24 contra a referência que o SM seleciona."""
from dominio import *
def transfer(a,n):
 if n=='direto':return a
 if n=='potencia_2.2':return a**2.2
 if n=='sRGB_inversa':return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
 raise ValueError(n)
def rmse(a):return float(np.sqrt(np.mean(a**2)))
def main():
 path=Path('../alvo/R24.npy')
 assert sha(path.read_bytes())=='86e55b492187b7401c74e67a656f972731b9eb95ad42359e41bf225c59a518f0'
 a=np.load(path)/255.
 x=extrair(a)
 alvos=np.array([line.split()[1:4] for line in ref.decode().splitlines()[14:278]],float).reshape(12,22,3)/100
 alvo=alvos[:,[0,1,2,4,5,6,8,9,10]].transpose(1,0,2).reshape(108,3)
 primarias=np.frombuffer(raw,'<d',count=9,offset=0x577f8).reshape(3,3)
 with open('referencia.csv','w',newline='') as f:
  w=csv.writer(f)
  w.writerow('entrada rmse_Y_corpo_pdf rmse_XYZ_corpo_pdf ganho_ajustado rmse_XYZ_apos_ganho erro_xyz_x86_max'.split())
  for tipo in ('direto','potencia_2.2','sRGB_inversa'):
   z=transfer(x,tipo)
   estimado=z@primarias.T
   escala=np.sum(alvo*estimado)/np.sum(estimado**2)
   s=Trace()
   r=s.rodar(2,255*transfer(a,tipo),tipo)
   ref_sm=np.vstack([s.dd(s.r(o+0xd198)+288*i+0xa0,3) for i in range(108)])/100.
   assert np.allclose(alvo,ref_sm,rtol=0,atol=1e-12)
   w.writerow([tipo,rmse(estimado[:,1]-alvo[:,1]),rmse(estimado-alvo),escala,rmse(escala*estimado-alvo),r['erro_xyz']])
if __name__=='__main__':main()
