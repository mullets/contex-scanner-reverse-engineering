from banco import *
def variants():
 for name,z in [('R03',raster(1200,.06,'con')),('HP',a.astype('u1').reshape(-1,3))]:
  for mask in ['normal','semA','semB','deslocar1','semSinal']:
   x=z.copy()
   if mask=='semA':x[:10680]=0
   if mask=='semB':x[10680:]=0
   if mask=='semSinal':x[:]=0
   if mask=='deslocar1':x[:10680]=np.roll(x[:10680],1,axis=0)
   for g in ([None,1,2,10,64] if mask=='normal' else [None]):yield name,x,g,mask
def run(t):
 name,x,g,mask=t
 s,w=trial(x,short=True,probe_origin=g)
 row=s[-1];assert row[1]=='0x10019d5e'
 return [name,g or 0,mask,*row[2:4],*row[6:8],*row[16:18],*row[26:30],*row[36:40],*row[12:16],*row[22:26],sum(r[1]=='0x1001a863' for r in s)]
if __name__=='__main__':
 with open('controles.csv','w') as h,ProcessPoolExecutor(2) as pool:
  w=csv.writer(h);w.writerow('perfil origem_experimental caso estadoA estadoB Asw0 Asw1 Bsw0 Bsw1 Araw0 Araw1 Braw0 Braw1 Af0 Af1 Bf0 Bf1 Aini Afim Ap0 Ap1 Bini Bfim Bp0 Bp1 chamada'.split())
  for r in pool.map(run,variants()):w.writerow(r);h.flush()
