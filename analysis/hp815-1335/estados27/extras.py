from banco import *
import base64,gzip
def extras():
 for z in cases():
  if z[0] in ('R03_0.05_3_0','HP_3'):
   for cam,var in [(1,2),(0,1),(1,1)]:
    yield (z[0]+'_cam'+str(cam)+'_v'+str(var),*z[1:],None,cam,var)
if __name__=='__main__':
 with ProcessPoolExecutor(2) as pool:
  results=dict(pool.map(test,extras()))
 for r in results.values():r.pop('native')
 Path('estados27/extras.json.gz.b64').write_bytes(base64.encodebytes(gzip.compress(json.dumps(results,default=int).encode(),mtime=0)))
