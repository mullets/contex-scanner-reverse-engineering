from audit import *
import re,hashlib
def unpack(file):
 b=Path(file).read_bytes()
 assert hashlib.md5(b).hexdigest() in ['5e9607ce8672234bb3700639f94c8fef','8fb560ba731547678f54d5500992a521']
 n=int(re.search(rb'DataPointer= *(\d+)',b)[1])
 for name,sz in re.findall(rb'([\w.]+)= *(\d+)',b[:n])[1:]:
  d=b[n:n+int(sz)];n+=int(sz)
  if name.startswith(b'Oscil'):
   p=int(re.search(rb'DataPointer= *(\d+)',d)[1]);h=d[:p]
   assert b'FirmwareBuild=1335' in h and b'Firmware Revision=77' in h
   yield name.decode(),np.frombuffer(d[p:],'u1').reshape(2,10680,-1)
 assert n==len(b)
def run():
 with open('perfis.csv','w') as h,open('ensaios_dumps.csv','w') as log:
  f=csv.writer(h);f.writerow('arquivo fonte camera canal primeiro ultimo nao_zero mediana maximo'.split())
  w=csv.writer(log);w.writerow('arquivo fonte modelo canal EAX hostA hostB estadoA estadoB padrao inicioA ativoA inicioB ativoB comparacao erro continua sha256_text'.split())
  for name in ['SCANdump-1523.con','SCANdump-1527.con']:
   for src,z in unpack(name):
    for j in range(2):
     for ch in range(z.shape[2]):
      t=z[j,:,ch];k=np.flatnonzero(t)
      f.writerow([name,src,'AB'[j],ch,k[0],k[-1],len(k),np.median(t[k[0]:k[-1]+1]),max(t)])
    if z.shape[2]!=3:continue
    for ch in range(3):w.writerow([name,src,'real',ch,*trial(z.reshape(-1,3),ch=ch)])
    if src=='Oscil_unadjust.con':
     for model in ['ideal','con']:
      for dpi in [600,1200,2400]:
       r=raster(dpi,.06,model).reshape(2,10680,3)
       for j in range(2):
        valid=np.flatnonzero(z[j,:,1]);a1,b1=valid[0],valid[-1]
        k=np.flatnonzero(r[j,:,1]);old=r[j,k,1]
        r[j]=0
        r[j,a1:b1+1]=np.round(np.interp(np.linspace(0,len(k)-1,b1-a1+1),np.arange(len(k)),old))[:,None]
       w.writerow([name,'R03_'+str(dpi),model,1,*trial(r.reshape(-1,3))])
if __name__=='__main__':run()
