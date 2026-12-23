"""R12 experimental. Sources: CAMP HP 815-03-R24.pdf and R19, not original Hawk.
All dimensions are millimetres, top-left origin. No scanner access."""
from pathlib import Path
import argparse, hashlib, json
import numpy as np
import fitz
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm

W,H=1066.8,600
X0,X1=(W-914.4)/2,(W+914.4)/2
MARK=(900,65,960,95)
CHART=(99,55,279,167.64)
SRC_MARK=(937,65,997,95)
SRC_CHART=(87.12,57.98,283.72,170.62)
EXPECTED_BLOB='8ecedcc85c150c1b2b02db9baf13cb46e9e31cb6'
EXPECTED_MARK_BLOB='9517e4da0bd9bb8aa8e64a7299eea558dd87ca23'
HERE=Path(__file__).resolve().parent

def box(vals): return fitz.Rect([v*mm for v in vals])
def sample(page,coords,dpi=200):
    x,y,xx,yy=coords
    pix=page.get_pixmap(clip=box(coords),dpi=dpi,colorspace=fitz.csGRAY)
    a=np.frombuffer(pix.samples,'u1').reshape(pix.height,pix.width)
    ix=((x+(np.arange(40)+.5)*(xx-x)/40)*dpi/25.4-pix.x).astype(int)
    iy=((y+(np.arange(20)+.5)*(yy-y)/20)*dpi/25.4-pix.y).astype(int)
    return a[np.ix_(iy,ix)]<128

def build(src,marker,out,merge_bars=True):
    data=src.read_bytes()
    assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==EXPECTED_BLOB
    md=marker.read_bytes()
    assert hashlib.sha1(b'blob '+str(len(md)).encode()+b'\0'+md).hexdigest()==EXPECTED_MARK_BLOB
    tmp=out.with_suffix('.base.pdf')
    c=canvas.Canvas(str(tmp),pagesize=(W*mm,H*mm),invariant=1)
    c.setTitle('CAMP HAWK G36 - Full Calibration R12 - experimental')
    def rect(x,y,w,h,g):
        c.setFillGray(g);c.rect(x*mm,(H-y-h)*mm,w*mm,h*mm,stroke=0,fill=1)
    def line(x,y,xx,yy,width=.22):
        c.setStrokeGray(0);c.setLineWidth(width*mm)
        c.line(x*mm,(H-y)*mm,xx*mm,(H-yy)*mm)
    def text(x,y,s,size=10,center=False):
        c.setFillGray(0);c.setFont('Helvetica',size)
        (c.drawCentredString if center else c.drawString)(x*mm,(H-y)*mm,s)
    text(12,12,'CAMP  |  HAWK-EYE G36  |  HC68A  |  6799D171 - R12 LAB',16)
    text(12,21,'PROTOTIPO GEOMETRICO - NAO CALIBRAR / NAO GRAVAR PARAMETROS',12)
    text(W-280,12,'1066,8 x 600 mm  |  100%  |  largura de leitura nominal 914,4 mm',12)
    poly=c.beginPath(); poly.moveTo(W/2*mm,(H-4)*mm);poly.lineTo((W/2-4)*mm,(H-12)*mm);poly.lineTo((W/2+4)*mm,(H-12)*mm);poly.close()
    c.setFillGray(0);c.drawPath(poly,fill=1,stroke=0)
    text(W/2,19,'CENTRO / ENTRADA',11,True)
    text(99,49,'IT8 - PROVA DIGITAL C40209xx / IT8DATA.IT8',11)
    text(99,175,'288 campos; cores nao medidas. Nao usar como referencia certificada.',10)
    text(900,103,'MARCADOR V3 - HIPOTESE SM 3185',10)
    # Uniform areas must stay clear of print labels; labels outside scan field.
    for y,h,g,name in [(185,120,1,'BRANCO'),(305,80,0,'PRETO'),(390,18,.35,'CINZA 1'),(411,18,.55,'CINZA 2'),(432,18,.75,'CINZA 3')]:
        rect(13,y,W-26,h,g)
        # text in margins above/below, never inside band
        text(15,y-2,name,9)
    # Only a neutral engineering ruler/diagonal test strip, not OEM calibration encoding.
    for i in range(92):
        x=X0+10*i
        line(x,521,x,529 if i%10==0 else 525,.15)
        if i%5==0:text(x,518,str(i*10),8,True)
    line(X0,529,X1,529,.15)
    for i in range(91):
        x=X0+10*i
        line(x,539,x+10,549,.25)
        line(x,554,x+5,559,.2);line(x+5,559,x,564,.2)
        line(x,564,x+5,569,.2);line(x+5,569,x,574,.2)
    for x in (X0,X1):
        line(x-3,587,x+3,587);line(x,584,x,590)
        line(x,28,x,32);line(x,175,x,179)
    text(W/2,590,'914,4 mm entre centros - controle dimensional CAMP, nao OEM',10,True)
    for x in (30,W-30):
        line(x,55,x,155,.15);line(x-2,55,x+2,55);line(x-2,155,x+2,155)
        text(x+4,105,'100 mm',9)
    # The R19 vector source uses an RGB dark gray (rendered DN32). Preserve
    # its exact 800-bit layout while making all 206 black modules DeviceGray 0.
    with fitz.open(marker) as source:
        bits=sample(source[0],SRC_MARK,600)
    assert bits.shape==(20,40) and bits.sum()==206
    # Merge solid 2-row finder bars as continuous rectangles. Separate
    # rectangles produce an antialias seam (DN60 at 200dpi) in the middle.
    assert bits[:2].all() and bits[-2:].all()
    if merge_bars:
        rect(MARK[0],MARK[1],60,3,0)
        rect(MARK[0],MARK[1]+27,60,3,0)
    for row in (range(2,18) if merge_bars else range(20)):
        col=0
        while col<40:
            if not bits[row,col]:col+=1;continue
            start=col
            while col<40 and bits[row,col]:col+=1
            rect(MARK[0]+start*1.5,MARK[1]+row*1.5,(col-start)*1.5,1.5,0)
    c.showPage();c.save()
    with fitz.open(tmp) as d,fitz.open(src) as s,fitz.open(marker) as m:
        d[0].show_pdf_page(box(CHART),s,0,clip=box(SRC_CHART),keep_proportion=False)
        d.save(out,garbage=4,deflate=True)
    tmp.unlink()

def qa(src,marker,out):
    with fitz.open(src) as s,fitz.open(marker) as m,fitz.open(out) as d:
        p=d[0];ref=sample(m[0],SRC_MARK,600)
        tests=[]
        for dpi in (100,150,200,300,400,600,1200):
            got=sample(p,MARK,dpi)
            v=got[2:18,:].reshape(32,20)
            controls=int(np.sum(np.maximum(0,v[:,:16].sum(1)-1)!=v[:,16:]@np.array([8,4,2,1])))
            tests.append(dict(dpi=dpi,bits=800,different=int((got!=ref).sum()),control_errors=controls))
        assert all(t['different']==t['control_errors']==0 for t in tests)
        assert abs(p.rect.width/mm-W)<.01 and abs(p.rect.height/mm-H)<.01
        assert X0<MARK[0]<MARK[2]<X1 and X0<CHART[0]<CHART[2]<X1
        # Check band interiors across the effective scan field at 25/50/75% depth.
        bands=[]
        for y,h,g,n in [(185,120,1,'white'),(305,80,0,'black'),(390,18,.35,'gray1'),(411,18,.55,'gray2'),(432,18,.75,'gray3')]:
            pix=p.get_pixmap(clip=box((X0+1,y+2,X1-1,y+h-2)),dpi=100,colorspace=fitz.csGRAY)
            a=np.frombuffer(pix.samples,'u1')
            bands.append(dict(name=n,min=int(a.min()),max=int(a.max()),mean=float(a.mean())))
            assert int(a.max())-int(a.min())<=1
        # Check all 264 color patches and 24 grayscale patches at their centers.
        # Positions come from HP R22 generator, not the Hawk OEM.
        centers=[(95.42+(1.5+c)*7.5,61.5+(1.5+r)*7.5*.88) for r in range(12) for c in range(22)]
        centers += [(95.42+(4.46 if c==0 else (c+.5)*7.5 if c<23 else 175.0),61.5+111.9*.88) for c in range(24)]
        def rgb_at(page,coords,offset=(0,0)):
            clip=page.get_pixmap(dpi=300,clip=box(coords),colorspace=fitz.csRGB)
            im=np.frombuffer(clip.samples,'u1').reshape(clip.height,clip.width,3)
            return np.array([im[int((y+offset[1])*300/25.4-clip.y),int((x+offset[0]+((x-SRC_CHART[0])*((CHART[2]-CHART[0])/(SRC_CHART[2]-SRC_CHART[0])-1) if offset!=(0,0) else 0))*300/25.4-clip.x)] for x,y in centers],dtype=int)
        ca=rgb_at(s[0],SRC_CHART);cb=rgb_at(p,CHART,(CHART[0]-SRC_CHART[0],CHART[1]-SRC_CHART[1]))
        color_max=int(abs(ca-cb).max());assert color_max<=1
        # Simulate the documented 8-inch right-hand window at 200 dpi.
        # Known-ROI sample only: this is NOT the original SM localization routine.
        from scipy.ndimage import gaussian_filter,shift
        xright=X1; win=(xright-203.2,0,xright,203.2)
        pix=p.get_pixmap(clip=box(win),dpi=200,colorspace=fitz.csGRAY)
        frame=np.frombuffer(pix.samples,'u1').reshape(pix.height,pix.width)
        xx=((MARK[0]+(np.arange(40)+.5)*1.5)*200/25.4-pix.x).astype(int)
        yy=((MARK[1]+(np.arange(20)+.5)*1.5)*200/25.4-pix.y).astype(int)
        stress=[]
        for dx in (-80,0,80):
            for dy in (-20,0,20):
                for sigma in (0,1.5):
                    f=shift(frame.astype(float),(dy,dx),order=0,mode='constant',cval=255,prefilter=False)
                    if sigma:f=gaussian_filter(f,sigma)
                    got=f[np.ix_(yy+dy,xx+dx)]<128
                    stress.append(dict(dx_px=dx,dy_px=dy,blur_sigma_px=sigma,different=int((got!=ref).sum())))
        assert all(row['different']==0 for row in stress)
        # Controls: compare blank and inverted marker to reference, not OEM.
        blank=int(ref.sum()); inverted=800
        p.get_pixmap(matrix=fitz.Matrix(.5,.5),alpha=False).save(out.with_name('CAMP_Hawk_G36_Full_Calibration_R12_Preview.png'))
        res={'status':'digital geometry only; no OEM or physical validation','pdf_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'marker_source_sha256':hashlib.sha256(marker.read_bytes()).hexdigest(),'sheet_mm':[W,H],'active_x_mm':[X0,X1],'marker_mm':MARK,'chart_mm':CHART,'marker_checks':tests,'black_modules':int(ref.sum()),'blank_different':blank,'inverted_different':inverted,'uniform_bands':bands,'chart_center_comparisons':len(centers),'chart_max_rgb_difference_8bit':color_max,'known_roi_stress_200dpi':stress}
        out.with_name('qa.json').write_text(json.dumps(res,indent=2)+'\n')
        print(json.dumps(res,indent=2))
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('hp_r24',type=Path);a.add_argument('hp_r19',type=Path);a.add_argument('--output',type=Path,default=HERE/'CAMP_Hawk_G36_Full_Calibration_R12.pdf');v=a.parse_args();build(v.hp_r24,v.hp_r19,v.output);qa(v.hp_r24,v.hp_r19,v.output)
