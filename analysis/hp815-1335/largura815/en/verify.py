"""Check the EN masters and compare their print patterns with the input PDFs."""
import csv, hashlib, json, os, sys
from pathlib import Path
if not __debug__:raise SystemExit('Run without -O.')
root=Path(__file__).resolve().parent
source=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else root.parent/'kit'
keys=json.loads((root/'checks.json').read_text())
sha=lambda data:hashlib.sha256(data).hexdigest()
for row in keys:
    assert sha((root/row['name']).read_bytes())==row['sha256']
print('Three English SHA-256 checks passed.')
originals=[source/r['name'].replace('_EN','') for r in keys]
if not all(p.exists() for p in originals):
    print('To compare geometry and pixels, pass the folder of original Portuguese PDFs.')
    sys.exit()
import fitz
regions=[
 [('optical',1200,(0,59,1100,61))],
 [('focus upper',1200,(0,59,1066.8,61)),('focus middle',1200,(0,119,1066.8,121)),('focus lower',1200,(0,179,1066.8,181))],
 [('marker',200,(928,62,1005,97)),('color',424,(84,54,287,172)),('top lines',424,(330,120,735,213)),
  ('bars',200,(0,307,1066.8,462)),('ruler and diagonals',424,(0,491,1066.8,580))]
]
report=[]
for src,k,areas in zip(originals,keys,regions):
    assert sha(src.read_bytes())==k['original_sha256']
    with fitz.open(src) as a,fitz.open(root/k['name']) as b:
        x,y=a[0],b[0]
        assert len(a)==len(b)==1 and x.rect==y.rect and x.get_fonts()==y.get_fonts()
        shapes=x.get_drawings()
        assert shapes==y.get_drawings()
        for i in range(1,a.xref_length()):
            if i not in x.get_contents() and a.xref_is_stream(i):
                assert a.xref_stream(i)==b.xref_stream(i)
        for name,dpi,rect in areas:
            clip=fitz.Rect(*(v*72/25.4 for v in rect))
            def fingerprint(p):
                pix=p.get_pixmap(clip=clip,dpi=dpi,colorspace=fitz.csRGB if name=='color' else fitz.csGRAY)
                return [pix.width,pix.height,sha(pix.samples_mv)]
            orig=fingerprint(x)
            assert orig==fingerprint(y)
            report.append([k['name'],len(shapes),name,dpi,*orig])
            print('Matched',k['name'],name,*orig[:2])
if '--save' in sys.argv:
    with (root/'regions.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('file paths_checked area dpi pixels_x pixels_y shared_sha256'.split())
        w.writerows(report)
