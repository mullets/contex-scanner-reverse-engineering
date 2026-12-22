from serie import *
import sys
def worker(key):
 cam,name=key
 k=name+'_'+'AB'[cam]
 r=execute(cam,name)
 Path(__file__).with_name(k+'.json').write_text(json.dumps(r,default=int,separators=(',',':')))
if __name__=='__main__':
 with ProcessPoolExecutor(3) as pool:
  list(pool.map(worker,[(cam,name) for name in sys.argv[1:] for cam in [0,1]]))
