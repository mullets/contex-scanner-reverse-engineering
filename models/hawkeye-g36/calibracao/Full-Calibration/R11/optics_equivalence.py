"""Compare the exact digital raster of all optical targets between R10 and R11."""
import sys,json,hashlib,fitz
from pathlib import Path
a,b,out=sys.argv[1:];p,q=fitz.open(a)[0],fitz.open(b)[0]
r=[]
for y in [250,340,420,525,544,557,567,585.5]:
 rect=fitz.Rect(70*72/25.4,(y-.05)*72/25.4,997*72/25.4,(y+.05)*72/25.4)
 x,z=[pg.get_pixmap(dpi=1200,colorspace=fitz.csRGB,clip=rect).samples for pg in [p,q]]
 r.append(dict(y_mm=y,equal=x==z,sha256=hashlib.sha256(x).hexdigest()))
assert all(x['equal'] for x in r)
Path(out).write_text(json.dumps(r,indent=2));print(r)
