"""Translate only caption strings and document titles in the three print masters.
Run with Python 3 and PyMuPDF 1.26.6. All lengths are millimetres unless noted.
"""
import hashlib, re, sys, json
from pathlib import Path
import fitz

root=Path(__file__).resolve().parent
source=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else root.parent/'kit'
sha=lambda b: hashlib.sha256(b).hexdigest()
masters={
    '815-01-R03':('66a8b1e2f4bbed80a2c2c559ebe2e9193921ce02b1d31200280f2fa627d5ad66','Optical adjustment'),
    '815-02-R01':('9370bae3278530d16a505a23ba07cedc1528ac2d78bc2063bb85c65a0badc9ff','Focus'),
    '815-03-R24':('7e354c5a083eefe49140a3592721c7f89015b4b2be09ba483a15b602de9b154d','Alignment and color | sRGB')
}
check='100 mm   /   CENTER TO CENTER'
r03=[
    r'CAMP    /    HP 815mfp     +     4200      \001      815-01-R03     OPTICAL ADJUSTMENT     /     R03',
    r'EXPERIMENTAL TEMPLATE     /     1100 \001 120 mm     /     SCALE 1:1',
    'AXIS OF SYMMETRY',check,
    r'1000 mm     /     OUTERMOST CENTERS     \001     100 mm INTERVALS',
    *[r'C     /     COARSE FOCUS     \001     0.30 mm PITCH','B     /     VERTICAL POSITION','A        /        WIDTH']*2,
    r'A    /    B     \001     SCAN LINE 60 mm FROM THE BASE',
    'USE ONLY IN THE FIXTURE     /     DO NOT FEED AS A LOOSE SHEET',
    'CHECK FIT WITH HOLDER Q1261-60038 BEFORE MOUNTING     /     UNCORRECTED GREEN FIELD',
]
r01=[
    r'FOCUS     /     R01     \001     OPTICAL TEST',
    'CENTER     /     MIDDLE BAND FOR FINE FOCUS',
    check,
    *[r'A     /     4.00 lp/mm     \001     AUXILIARY', r'B     /     3.33 lp/mm     \001     FINE FOCUS     /     CORRECTED BLUE', r'C     /     2.50 lp/mm     \001     AUXILIARY']*3,
    r'1066.8 \002 240 mm     /     100%     /     DO NOT FIT TO PAGE',
    'PROTOTYPE    /    CHECK THE SCALE BEFORE USE','CENTER',
]
r24=[
    'CENTER    /    FEED EDGE',
    'CAMP     /     815-03-R24     /     HP Designjet 815mfp and Scanner 4200     /     Alignment of cameras A and B',
    r'R24     /     A AND B ALIGNMENT     /     1,066.80 \327 600.00 mm     /     100%',
    'Experimental proof    /    V2 marker. Standard HP reference. Printed colors have not been measured. Do not save adjustments.',
    'Feed the top arrow first. Print at actual size. Check 200 mm on each side and 1,000 mm at the base.',
    'CAMP    /    IT8DATA.IT8    /    SIMULATION WITHOUT COLOR MEASUREMENTS',
    'R24    /    V2    /    IT8DATA.IT8    /    TEST',
    '1,000 mm',
    'SCALE CHECK     /     After drying, measure between the centers of the crosses.',
]
literal=re.compile(rb'\(([^()\n]*)\) Tj')
def captions(data,key):
    for m in literal.finditer(data):
        s=m[1]
        if s==b'1.000 mm' or (re.search(rb'[a-zA-Z]{2}',s) and s not in [b'100 mm',b'0 mm'] and b'815-02-R01' not in s):
            if key.endswith('R24') and s.startswith(b'R24     /     HP'):continue
            yield m

def width(doc,font,raw):
    s=re.sub(rb'\\([0-7]{3})',lambda m: bytes([int(m[1],8)]),raw)
    if font[1]=='ttf':
        widths=list(map(float,doc.xref_get_key(font[0],'Widths')[1].strip('[]').split()))
        return sum(widths[c] for c in s)
    return fitz.get_text_length(s.decode('cp1252'),fontname=font[3],fontsize=1000)
def convert(key,labels):
    h,title=masters[key]
    path=source/(key+'.pdf')
    name=root/(key+'_EN.pdf')
    assert sha(path.read_bytes())==h,key
    with fitz.open(path) as d:
        p=d[0]
        n,=p.get_contents()
        data=p.read_contents()
        elems=list(captions(data,key))
        assert len(elems)==len(labels),(key,len(elems),len(labels))
        fonts={f[4].encode():f for f in p.get_fonts()}
        other={j:sha(d.xref_stream(j)) for j in range(1,d.xref_length()) if j!=n and d.xref_is_stream(j)}
        content=data
        for i,(m,text) in reversed(list(enumerate(zip(elems,labels)))):
            font=fonts[re.findall(rb'/([A-Za-z0-9+]+) [\d.]+ Tf',data[:m.start()])[-1]]
            alt=text.encode('ascii')
            ratio=100*width(d,font,m[1])/width(d,font,alt)
            if key.endswith('R03') and i in (0,1,12) or key.endswith('R01') and i in (0,12) or key.endswith('R24') and i in (1,3,8):
                ratio=100
            print(key,i,round(ratio,2),text[:41])
            new=b'('+alt+b') Tj'
            if abs(ratio-100)>.001:new=(b'%.5f Tz '%ratio)+new+b' 100 Tz'
            content=content[:m.start()]+new+content[m.end():]
        d.update_stream(n,content)
        d.set_metadata(dict(d.metadata,title='CAMP | '+key+' | '+title,subject='HP 815mfp | Bench test | 100% scale'))
        d.save(name,no_new_id=True)
    with fitz.open(name) as d:
        p=d[0]
        assert all(sha(d.xref_stream(j))==v for j,v in other.items())
        assert p.read_contents()==content
        stripped=lambda t: literal.sub(b'() Tj',re.sub(rb'[\d.]+ Tz | [\d.]+ Tz',b'',t))
        assert stripped(data)==stripped(content)
        assert key in p.get_text()
        return dict(name=name.name,original_sha256=h,sha256=sha(name.read_bytes()),captions=len(labels),
                    dimensions_mm=[round(v*25.4/72,3) for v in (p.rect.width,p.rect.height)],noncaption_streams=other)
if __name__=='__main__':
    assert __debug__
    results=[convert(k,lines) for k,lines in zip(masters,(r03,r01,r24))]
    (root/'checks.json').write_text(json.dumps(results,indent=2)+'\n')
