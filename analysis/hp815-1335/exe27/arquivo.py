import json,base64,gzip
from pathlib import Path
p=Path(__file__).with_name("trace.json.gz.b64")
def save(data):
 p.write_bytes(base64.encodebytes(gzip.compress(json.dumps(data,default=int).encode(),mtime=0)))
def load():
 return json.loads(gzip.decompress(base64.decodebytes(p.read_bytes())))
