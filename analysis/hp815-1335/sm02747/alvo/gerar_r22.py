"""Prova digital da geometria IT8. Mesmos 288 valores DeviceRGB da R21."""
from pathlib import Path
import fitz, hashlib, re, sys

R21 = 'CAMP_HP815_4200_Contex_R21.pdf'
R22 = 'CAMP_HP815_4200_Contex_R22.pdf'
SHA21 = 'c3861da6ded0cc9d9c8b1e6d54a36b83f79910842a05209e579f04e8b53528d7'
def gerar(entrada,saida):
    assert hashlib.sha256(Path(entrada).read_bytes()).hexdigest() == SHA21
    with fitz.open(entrada) as d:
        pg=d[0]
        ref,=pg.get_contents()
        src=pg.read_contents()
        i=src.index(b'0 0 0 .48 k\nn 42 421.25')
        j=src.index(b'0 0 0 1 k\nn 937 533.5',i)
        rgb=re.findall(rb'(?m)^[.\d]+ [.\d]+ [.\d]+ rg$',src[i:j])
        assert len(rgb)==288
        body=[]
        def rect(x,y,w,h,c):
            body.append(c+b'\n'+f'n {95.42+x:.4f} {538.5-(y+h)*.88:.4f} {w:.4f} {h*.88:.4f} re f*\n'.encode())
        def label(x,y,text,size=2.65):
            width=fitz.get_text_length(text,fontname='helv',fontsize=size)
            body.append(f'BT /F1 {size} Tf 1 0 0 1 {95.42+x-width/2:.4f} {538.5-y*.88-size*0.35:.4f} Tm ({text}) Tj ET\n'.encode())
        body.append(b'q\n')
        rect(-5,-4,190,128,b'.4 g')
        rect(0,0,180,120,b'0 g')
        rect(1.42,1.3,177.16,117.5,b'.4 g')
        for x in (1.55,176.15):
            for y in (1.45,101.15):
                rect(x,y,2.3,2.4 if y<10 else 3.8,b'.92 g')
        for n,c in enumerate(rgb):
            if n<264:
                row,col=divmod(n,22)
                rect((1+col)*7.5,(1+row)*7.5,7.5,7.5,c)
            else:
                rect(1.42 if n==264 else (n-264)*7.5,105,6.08 if n in (264,287) else 7.5,13.8,c)
        body.append(b'1 g\n')
        for k in range(22):
            label((1.5+k)*7.5,4.1,str(1+k))
            label((1.5+k)*7.5,101.2,str(1+k))
        for k in range(12):
            label(4.2,(1.5+k)*7.5,chr(65+k))
            label(175.8,(1.5+k)*7.5,chr(65+k))
        body.append(b'Q\n0 g\n')
        label(90,129,'CAMP    /    IT8DATA.IT8    /    SIMULACAO SEM MEDICAO COLORIMETRICA',3.2)
        novo=(src[:i]+b''.join(body)+src[j:]).replace(b'R21',b'R22')
        assert novo.count(b'R22')==3
        d.update_stream(ref,novo)
        d.set_metadata(dict(d.metadata,title=d.metadata['title'].replace('R21','R22')))
        d.save(saida,deflate=True,no_new_id=True)
    with fitz.open(saida) as d:
        assert d[0].read_contents()==novo
    print(saida,hashlib.sha256(Path(saida).read_bytes()).hexdigest())
if __name__=='__main__':
    gerar(sys.argv[1] if len(sys.argv)>1 else '../limiar/'+R21,sys.argv[2] if len(sys.argv)>2 else R22)
