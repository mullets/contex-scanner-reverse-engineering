from ensaios import *
assert edition=='02885'
if __name__=='__main__':
 with ProcessPoolExecutor(3) as pool:
  d=dict(pool.map(simulate,[(c,m,None) for c in (0,1) for m in ('branco54','desfocado54')]))
 Path(__file__).with_name('negativos.json.gz.b64').write_bytes(base64.encodebytes(gzip.compress(json.dumps(d,default=int,separators=(',',':')).encode(),mtime=0)))
