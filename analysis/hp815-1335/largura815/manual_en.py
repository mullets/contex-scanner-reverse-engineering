from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.graphics.barcode.qr import QrCodeWidget
from reportlab.graphics.shapes import Drawing
from reportlab.graphics import renderPDF
import fitz,os,sys
from pathlib import Path
base=Path(__file__).resolve().parent
draft='--draft' in sys.argv[1:]
art=Path(os.getenv('M03_TARGETS',str(base/('kit' if draft else 'en'))))
tmp=Path('tmp/pdfs')
tmp.mkdir(exist_ok=True,parents=True)
name=tmp/'draft.pdf' if draft else Path('815-M03_Manual_A4_EN.pdf')
for n,f in [('r','400Regular'),('b','700Bold')]:pm.registerFont(TTFont(n,str(Path(os.getenv('INTER_FOLDER','/usr/share/fonts/truetype/artifacts/inter'))/('Inter_'+f+'.ttf'))))
pm.registerFont(TTFont('m',os.getenv('MONO_TTF','/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf')))
W,H=A4;L=42;R=W-L;D=R-L
c=canvas.Canvas(str(tmp/'base.pdf'),pagesize=A4,invariant=1,lang='en-US')
c.setTitle('815-M03  |  HP Designjet 815mfp  |  Service Bench Guide');c.setAuthor('CAMP')
c.setSubject('Camera adjustment and scanner maintenance | SCANtest 02885 and Scanner Maintenance 02747')
c.setCreator('CAMP')
nav='#112C40';txt='#223C49';teal='#006D68';pale='#E6F3F0';gray='#496270';line='#BCD0D4';warm='#FBEEE6';brown='#933D18';white='#FFFFFF';ice='#F1F5F7'
C=HexColor
def rect(x,y,w,h,col,edge=None):
 c.setFillColor(C(col));c.setLineWidth(.65);c.setStrokeColor(C(edge or col));c.rect(x,H-y-h,w,h,stroke=int(bool(edge)),fill=1)
def seg(x,y,X,Y,col=line,w=.7):
 c.setStrokeColor(C(col));c.setLineWidth(w);c.line(x,H-y,X,H-Y)
def t(x,y,s,n=10.5,f='r',col=txt,side='l'):
 wid=pm.stringWidth(s,f,n)
 if side=='c':x-=wid/2
 if side=='r':x-=wid
 if x+wid>W-24:print('long',pg,s)
 c.setFillColor(C(col));c.setFont(f,n);c.drawString(x,H-y,s)
def para(x,y,w,s,size=10.7,step=15.1,col=txt,font='r'):
 a=''
 for v in s.split():
  if pm.stringWidth((a+' '+v).strip(),font,size)>w:
   t(x,y,a,size,font,col);y+=step;a=''
  a=(a+' '+v).strip()
 if a:t(x,y,a,size,font,col)
 return y+step
def head(num,sec,title,sub):
 global pg
 pg=num
 rect(L,30,27,5,teal)
 t(L+36,36,'CAMP    /    HP DESIGNJET 815mfp',9.6,'b',nav)
 t(R,36,'815-M03    /    '+sec.upper(),9.2,'m',teal,'r')
 seg(L,49,R,49)
 t(L,89,title,25.4,'b',nav)
 if para(L,112,D,sub,11.5,16,gray)>148:print('SUB',pg)
 seg(L,796,R,796)
 t(L,814,'CAMP    /    Bench simulation    •    22 Dec 2026',8.5,'r',gray)
 t(R,814,'815-M03     /     '+str(num).zfill(2)+'   of   09',8.6,'m',teal,'r')
def box(y,ttl,desc,h=72,alert=False):
 a,b=(warm,brown) if alert else (pale,teal)
 rect(L,y,D,h,a);rect(L,y,3,h,b)
 t(L+14,y+19,ttl,10.8,'b',b)
 z=para(L+14,y+36,D-26,desc,10.15,14,txt)
 if z>y+h+2:print('BOX',pg,z-(y+h),ttl)
def step(y,n,ttl,body,end,red=False):
 color=brown if red else teal
 t(L,y,str(n).zfill(2),12,'m',color);t(L+31,y,ttl,12,'b',nav)
 z=para(L+31,y+18,D-31,body,10.65,15.15)
 if z>end:print('STEP',pg,n,z-end)
def url(x,y,s,u):
 t(x,y,s,9.5,'b',teal);a=pm.stringWidth(s,'b',9.5);seg(x,y+2,x+a,y+2,teal,.5)
 c.linkURL(u,(x,H-y-4,x+a,H-y+12),relative=0)
hp='https://h10032.www1.hp.com/ctg/Manual/bpp03953.pdf#page='
serv='https://www.scribd.com/document/518970983/cc800-815-4200-series'
def qr(u,x,y,d):
 w=QrCodeWidget(u,barLevel='M',barWidth=d,barHeight=d)
 obj=Drawing(d,d);obj.add(w);renderPDF.draw(obj,c,x,H-y-d);c.linkURL(u,(x,H-y-d,x+d,H-y))
def band(y,s):
 rect(L,y,D,23,nav);t(L+10,y+15.5,s,9.6,'b',white)
places=[]
def thumb(file,x,y,w,h):
 rect(x-1,y-1,w+2,h+2,white,line);places.append((pg-1,file,(x,y,x+w,y+h)))
head(1,'Overview','Adjusting both cameras','Sort the three test prints by the codes in the top corner. The guide plate the wizard asks for between target changes is part of the scanner. See the diagrams on page 2.')
band(150,'HP SEQUENCE     /     27   •   CAMERA ADJUSTMENT      →      SCANNER MAINTENANCE')
for y,code,title,size,use,ht in [
 (202,'815-01-R03','Optical adjustment','1,100 × 120 mm','Use for Test 27 and the Test 10 trace. Mount the strip on the optical target holder. Never feed it loose.',22.91),
 (312,'815-02-R01','Fine focus','1,066.8 × 240 mm','Use for Test 27 and the Test 9 readings. Select the middle band B, with 3.33 line pairs per millimeter.',47.24),
 (434,'815-03-R24','Stitching and color','1,066.8 × 600 mm','Used in simulations of Test 11 and Scanner Maintenance. Check the center arrow, color chart and V2 marker.',118.11)]:
 thumb(code,L+1,y+34-ht*.5,210,ht)
 t(275,y,code,12.2,'m',teal);t(275,y+20,title,14,'b',nav)
 t(275,y+37,size,10,'b',gray);para(275,y+54,R-275,use,10.2,14)
 if y<400:seg(L,y+92,R,y+92)
t(L,579,'Use these thumbnails for identification. Print each target from the PDF with the matching code.',9.5,'r',gray)
seg(L,595,R,595)
t(L,620,'How to use this guide',13,'b',nav)
para(L,640,D,'Set up the equipment on page 3. Follow the Test 27 wizard on page 4. Pages 5 and 6 cover the diagnostics and the AB check. See page 7 for Scanner Maintenance, page 8 for results and page 9 for the service record.',10.6,15)
box(697,'Limits of the three test prints','These CAMP reproductions are experimental. The simulation cannot validate a physical print. Test 11 and Scanner Maintenance can save settings. Use a verified reference target before writing any settings.',77,True)
c.showPage()
head(2,'Preparation','Where is the original guide plate?','The guide plate holds the paper against the glass. It is part of the scanner. HP lists this assembly for the 815mfp and Scanner 4200 under part number Q1278-60010.')
catalogo='https://cdn.shopify.com/s/files/1/1083/1086/files/cc800ps_cc815mfp_4200_Service_Manuals.pdf?9878984334271461826'
photo='https://www.ebay.com/itm/225970858305'
english=True
def vistas(superior,y):
 rect(L,y,D,102,ice)
 x=L+18;w=D-36;cy=y+52
 def quad(x,y,w,h,col,edge=None):
  c.setFillColor(C(col));c.setStrokeColor(C(edge or col));c.setLineWidth(.45);c.roundRect(x,H-y-h,w,h,2,fill=1,stroke=1)
 def disc(x,y,r,col):
  c.setFillColor(C(col));c.circle(x,H-y,r,stroke=0,fill=1)
 quad(x,cy-26,w,52,'#21394A')
 rect(x+6,cy-29,w-12,3,'#536A7B')
 rect(x+6,cy+26,w-12,3,'#112B3F')
 for i in (-1,1):
  ref=x if i==1 else x+w
  def q(a,b,d,e,f):quad(ref+(a if i==1 else -a-d),cy+b,d,e,f)
  if superior:
   q(-3,-17,14,34,nav);q(3,-14,22,28,gray)
   for j in (-1,1):
    q(13,13*j-3,20,6,'#4DD3BD')
    q(31,6*j-4,62,8,'#A1B5C0')
    q(35,6*j-1,23,2,'#5F7588')
    disc(ref+77*i,cy+6*j,1.3,nav)
   q(94,-15,33,30,'#122536');q(99,-11,22,22,'#455D6B')
   q(105,-12,14,24,'#0A2432')
   for shift in (-9,9):disc(ref+112*i,cy+shift,1.45,line)
   q(119,-13,6,26,'#9DE6DB')
   for a in (10,60,147,218):
    for b in (-22,22):disc(ref+i*a,cy+b,1,'#96AAB7')
   seg(ref+i*112,cy-6,ref+i*112,cy-36,teal,.8)
   seg(ref+i*20,cy+17,ref+i*20,cy+36,teal,.8)
   t(ref+i*112,cy-38,'HANDLE' if english else 'ALÇA',7.8,'b',teal,'c')
   t(ref+i*20,cy+44,'LATCH' if english else 'TRAVA',7.8,'b',teal,'c')
  else:
   for a in (29,59,89,119,158,196,219):
    for b in (-18,18):
     q(a-7,b-5,14,10,nav)
     q(a-5,b-3,10,6,'#E3B155')
     q(a-5,b-2,10,1,'#FFDD92')
     q(a-1,b-3,2,6,gray)
   q(-2,-10,6,20,'#476374')
   for b in (-18,18):disc(ref+i*10,cy+b,1.2,'#96AAB7')
 if not superior:
  quad(x+5,cy-9,w-10,18,'#DFE9E9')
  quad(x+5,cy-6.75,w-10,13.5,white)
  for j in (-1,1):
   seg(x+w/2,cy+16*j,x+w/2,cy+34*j,teal,.8)
   t(x+w/2,cy+(44 if j==1 else -38),'ROLLERS' if english else 'ROLETES',7.8,'b',teal,'c')
 else:
  quad(x+w/2-28,cy-6,56,12,line)
  t(x+w/2,cy+2.6,'Q1278-60010',7.3,'m',nav,'c')
def detalhes(x,i):
 y=483
 rect(x,y,162,121,ice)
 def line(a,b,u,v,col=nav,width=1):
  seg(x+a,y+b,x+u,y+v,col,width)
 def path(points,color):
  c.setFillColor(C(color))
  path=c.beginPath();path.moveTo(x+points[0][0],H-y-points[0][1])
  for a,b in points[1:]:path.lineTo(x+a,H-y-b)
  path.close();c.drawPath(path,fill=1,stroke=0)
 def circ(a,b,r,cl):
  c.setFillColor(C(cl));c.circle(x+a,H-y-b,r,fill=1,stroke=0)
 if i==0:
  path([(11,75),(33,51),(152,51),(129,75)],'#C3D2D8')
  path([(11,75),(129,75),(129,94),(11,94)],'#92A9B5')
  path([(129,75),(152,51),(152,70),(129,94)],'#65828F')
  path([(23,58),(18,20),(137,20),(142,58)],'#98ADB5')
  path([(23,58),(21,24),(134,24),(139,58)],'#DCE6E7')
  path([(22,68),(31,57),(142,57),(132,68)],nav)
  for a in (31,115):line(a,63,a+10,63,'#99EFDF',2)
  for a in range(17,121,12):line(a,77,a,81,white,.5)
  path([(29,85),(34,79),(115,79),(110,85)],'#D7EEF1')
  line(30,85,110,85,teal,1)
  t(x+71,y+108,'GLASS' if english else 'VIDRO',7.6,'b',teal,'c')
  line(71,102,71,84,teal,.8)
 elif i==1:
  rect(x+15,y+18,132,82,'#99B0BC')
  rect(x+20,y+23,121,72,nav)
  rect(x+31,y+30,40,58,gray)
  for j in (42,75):
   rect(x+43,y+j-5,31,10,'#65D6C6')
   rect(x+73,y+j-3,59,6,'#BDCBD3')
   circ(123,j,1.8,gray)
   circ(58,j,12,'#E5F4EF');circ(58,j,10,'#00806F');circ(58,j,6.8,'#65D6C6')
   line(54,j,62,j,nav,1.4)
  rect(x+71,y+53,64,11,'#314C5C')
  for a in (25,136):
   for b in (28,90):circ(a,b,1.5,linecol)
 elif i==2:
  path([(10,80),(136,80),(151,64),(25,64)],'#688391')
  path([(10,80),(136,80),(136,92),(10,92)],nav)
  path([(136,92),(151,76),(151,64),(136,80)],'#193446')
  for a in (20,114):line(a,73,a+10,73,'#99E2DB',2.3)
  for a in (43,102):
   path([(a,76),(a,54),(a+6,48),(a+12,48),(a+12,70),(a+9,71),(a+9,52),(a+6,52),(a+3,55),(a+3,76)],nav)
   line(a+6,40,a+6,20,teal,1.8)
   path([(a+6,16),(a+1,23),(a+11,23)],teal)
linecol='#D2E0DB'

def window(arq,y,h,ratio,dy): vistas(arq=='cima',y)
t(L,158,'01   Top view',12,'b',nav);t(R,158,'Handles and latches',10.5,'r',gray,'r')
window('cima',169,102,648/1600,-7)
t(L,297,'02   Underside',12,'b',nav);t(R,297,'White strip and two rows of rollers',10.5,'r',gray,'r')
window('baixo',308,102,619/1570,12)
url(L,429,'View guide plate photos  /  Legacy Print Supplies',photo)
t(R,429,'Diagrams, not to scale',9,'r',gray,'r')
seg(L,446,R,446)
t(L,470,'Location under the cover',12.6,'b',nav);t(R,470,'Power off and unplug before opening for cleaning.',9,'b',brown,'r')
for i,ttl in enumerate(['Position over the glass','Latch at each end','Two lifting handles']):
 x=L+i*174
 detalhes(x,i)
 t(x+81,622,ttl,9.7,'b',nav,'c')
url(L,646,'View HP illustrations  /  Service manual, pp. 3-10 and 4-5',catalogo+'#page=61')
box(670,'What to reinstall for the internal adjustment in Test 27','When the wizard asks for the Original Guide Plate, remove the R03 fixture and reinstall the entire guide plate with the white strip facing down. Check that both ends are seated. Keep the glass clear of paper until the next prompt.',89)
c.showPage()
head(3,'Before you start','Setting up the bench','Complete these checks before opening the wizard. Use the diagrams on page 2 to distinguish the pressure bar, glass and optical target holder.')
band(147,'PRINTING    /    EACH TARGET HAS ITS OWN LARGE-FORMAT PDF')
step(196,1,'Print one proof of each file','Print each target in one piece at actual size (100%). Turn off automatic roll fitting, borderless expansion and cropping. The print shop can rotate the entire file to fit the paper. Preserve all printed margins.',265)
step(276,2,'Check dimensions, color and flatness','After drying, measure between the indicated centerlines. Check 100 mm on R03 and R01, and 1,000 mm on R03 and R24. Also check the 200 mm side marks on R24. If the print scale is wrong, do not compensate at the scanner.',348)
step(356,3,'Preserve the R24 color profile','Honor the embedded sRGB profile and apply the printer and paper profile only once. Disable automatic enhancements. Inspect the chart, marker and fine lines. The embedded profile cannot certify the printed colors.',430)
band(439,'EQUIPMENT    /    BEFORE THE SESSION')
step(488,4,'Disconnect power before cleaning','Switch off and unplug the scanner. Follow pages 24 to 27 of the HP user guide. Use a lint-free cloth. Never spray the scanner directly. Let the glass, guide plate and rollers dry. Reinstall the plate and close the cover.',555)
step(567,5,'Warm up the scanner and record the initial settings','Turn on the scanner and wait at least one hour. Check the indicator lights, FireWire connection and software versions. Verify that both cameras are present. Save a baseline scan. Export the current settings if possible.',641)
seg(L,650,R,650)
url(L,671,'HP illustrated cleaning instructions, pp. 24 to 27',hp+'30')
t(L,689,'The QR code opens the illustrated section of the HP guide.',9.7,'r',gray)
qr(hp+'31',R-87,654,87)
para(L,721,D-100,'If communication drops, stop. Restore the connection before starting any procedure that may save settings.',11.2,15.5,brown,'b')
c.showPage()
head(4,'SCANtest 02885','Test 27  /  Camera adjustment','The Camera Adjustment Wizard alternates between the optical target, guide plate and focus sheet. Wait for detection at each prompt.')
box(149,'Service procedure for qualified technicians','The HP procedure involves working inside the powered scanner. Follow the service manual for preparation, disassembly and reassembly. Do not start if the holder is unsuitable or either camera is missing.',84,True)
step(262,1,'Open the Test 27 wizard and check the tools','Verify that the cameras are installed and the covers are set up as HP specifies. Select 27 in SCANtest 6. Read the instructions on each screen before selecting Next.',324)
step(338,2,'Mount 815-01-R03 on the optical target holder','At the Optical Adjustment Pattern prompt, remove the guide plate shown on page 2. Seat the fixture against the control panel side and the back of the scanner. Wait for the camera checks. The HP tool number is Q1261-60038.',410)
step(418,3,'Reinstall the scanner guide plate','At the Original Guide Plate prompt, remove R03 and its holder. Refit the plate over the glass. Leave the paper path empty until the internal adjustment is complete.',476)
step(490,4,'Insert 815-02-R01 at the focus prompt','At the front opening, insert the left corner first, then seat the right. Position the middle band B, 120 mm from the top. Wait for detection. Select the box for camera A, closest to the control panel. Follow the focus prompts.',557)
step(570,5,'Return to R03 and check the readings','When prompted, remove R01 and the guide plate. Reseat the R03 fixture. Check that the center is at zero and the horizon lines up with the arrows. Check for 6.0 on the screen when the width scale appears. Recheck after tightening.',638)
step(650,6,'Select B and recheck both cameras without further adjustment','Repeat the target changes requested for B. Then recheck A and B without moving either adjustment. Record both results on page 9. If either camera fails, suspend automatic maintenance.',724)
seg(L,729,R,729)
url(L,752,'HP Designjet Scanner Series  /  Service manual, pp. 5-7 to 5-14',serv)
c.showPage()
head(5,'Diagnostics','Tests 9, 10 and 11','Use these service checks when available. HP’s main procedure goes from the Test 27 wizard to Scanner Maintenance, described on page 7.')
band(149,'09    /    FOCUS     •     815-02-R01')
step(197,1,'Read A, B and the AB transition separately','With the guide plate installed, position the middle band B of R01 in the optical path. Use the focus mode shown in the software. Record all three readings. Recheck any failure at the transition even if A and B both show OK.',265)
step(275,2,'Repeat the check if the transition is near the limit','The version tested used nominal thresholds of 0.70 for each camera and 0.80 for the transition. If AB is near the limit, follow page 6 before proceeding. Wait for ten valid readings to refresh the average.',345)
band(353,'10    /    SIGNAL TRACE     •     815-01-R03')
step(401,3,'Compare both traces in service mode','If Test 10 is available, mount R03 in the optical target position. Compare the A and B profiles. Look for loss of contrast, breaks or a flat signal. Save a screenshot. If the mode is missing, record “unavailable.”',471)
box(475,'Test 10 requires visual interpretation','The software can display a flat signal accurately. Test 10 does not assess optical quality automatically.',68)
band(561,'11    /    ALIGNMENT AND STITCHING     •     815-03-R24 IN THE SIMULATION')
step(610,4,'Decide whether to test stitching separately','Test 11 can save settings. Run it on hardware only with a compatible reference and a defined service procedure. Remove the fixture and reinstall the guide plate and cover. When prompted, feed the marked edge first.',683,True)
step(693,5,'Check vertical alignment first and then stitching','Record the results for each axis. If the wizard keeps asking you to repeat a step or a line jumps at the seam, stop and save a screenshot. Do not add the Test 11 corrections again in Scanner Maintenance.',776)
c.showPage()
head(6,'Test 9 • R01','When AB is close to 0.80','AB compares contrast at the two adjoining camera edges. Similar readings can occur even when both sides are out of focus. Always check all three indicators.')
band(149,'EXAMPLE    /    THE TWO CASES THAT CHANGED IN THE SIMULATION')
for x,w in [(L,155),(L+174,155),(L+348,D-348)]:
 i=0 if x==L else 1 if x<L+348 else 2
 rect(x,186,w,100,[ice,warm,pale][i])
 t(x+10,205,['1,200 ppi preview','Vector calculation','After fine adjustment'][i],9.6,'b',nav)
 t(x+10,237,['0.8000','0.7944','0.9907'][i],20.6,'b',[gray,brown,teal][i])
 t(x+10,258,['84 / 105','85 / 107','107 / 108'][i],10,'m',txt)
 t(x+10,276,['OK at the limit','AB failed','Stable OK reading'][i],9.5,'b',[gray,brown,teal][i])
para(L,308,D,'The test divides the lower contrast by the higher one. The pixel preview rounded the measurement. Integrating the vector bars on the same sheet gave 85 for A and 107 for B. Fine adjustment raised A to 108 while B stayed at 107.',10.45,14.5)
step(380,1,'Check the position and let the reading settle','Keep R01 flat with the middle band B in place. Wait for ten valid readings at the same position. The average includes earlier readings. Record A, B and AB. Repeat if the signal fluctuates or the screen shows Failed.',448)
step(460,2,'Identify the side with lower contrast','The technician can compare the two edges in the oscilloscope’s Corrected mode using the blue channel and the center pattern of 3.33 line pairs per millimeter. AB alone cannot identify which camera needs adjustment.',528)
step(541,3,'Recheck focus and scan width after adjustment','If necessary, maximize stable contrast at the weaker edge while preserving the other. Recheck focus, width, centering and the horizon in Test 27. Return to Test 9, wait for the average to settle and record all three readings.',611)
box(620,'When to stop','AB can approach 1 even when both sides have low contrast. If A or B fails or the reading is unstable, stop before color calibration. Do not shift the sheet to obtain an OK reading.',90,True)
para(L,734,D,'These simulated readings do not indicate which way to turn a lens or how many turns to make on the actual scanner.',9.7,13.8,gray)
url(L,775,'HP  /  Focus and scan width, service manual, chapter 5',serv)
c.showPage()
head(7,'Maintenance 02747','Scanner Maintenance','After Test 27, the software checks vertical alignment, horizontal stitching and color. Allow about 20 minutes for the automatic cycle after warm-up.')
box(148,'Before calibrating the actual scanner','The 815mfp accepts 43″ media and scans 42″. R24 fits at full size. HP specifies a 40″ sheet for kit Q1261-60037. The software can save settings automatically. Use R24 for test scans only and preserve the existing calibration until you validate the print.',90,True)
step(263,1,'Remove the holder and restore the paper path','With the area clean, refit the guide plate shown on page 2 and the top cover as the service manual directs. Close the Camera Adjustment Wizard and SCANtest. Wait for the restart and check that only the green light is on.',332)
step(347,2,'Open the wizard when the reference is ready','On the control panel, select Setup → Scan Options → Scanner Maintenance. Confirm that you have a suitable reference target before proceeding. Wait for the insertion prompt.',406)
step(418,3,'Center the leading edge','Place the sheet printed side down. Line up the center arrow with the center of the scanner. Feed the edge with the arrow first, keeping the sheet straight. Follow the on-screen instructions.',490)
rect(L,492,D,94,ice)
thumb('815-03-R24',L+11,501,130,73.12)
t(L+157,517,'Printed side of R24 before turning it over',10.8,'b',nav)
para(L+157,536,D-168,'The arrow is on the color chart edge. Align it with the scanner center. The 52 cm mark on the ruler is on the same axis. Feed the edge with the line patterns last.',10.15,14.5)
step(615,4,'Wait for all steps to finish','Do not pull the paper during the cycle. Record the final message and any warnings. If identification fails, check the printed side, arrow, scale and cleanliness. Do not move the marker or write on the sheet.',683)
step(695,5,'Make a control scan and store the targets','Check a line crossing the seam and inspect neutral tones across the full width. Compare with the initial scan. Store the targets flat, dry and away from light. If a line jumps or a color cast appears, suspend scanning of the collection.',777)
c.showPage()
head(8,'Results','What passed in simulation','Eight initial A/B configurations were tested with and without a separate Test 11. Both sequences started from the same mechanical adjustment in Test 27.')
band(149,'STAGE')
t(L+144,164.5,'RESULT',9.6,'b',white);t(L+277,164.5,'BENCH OBSERVATIONS',9.6,'b',white)
for i,(a,b,d) in enumerate([
 ('27   Adjustment','8 of 8 completed','Both cameras kept their OK readings on rechecks without movement.'),
 ('09   Focus','8 of 8 passed','6 passed after the first Test 27. Fine adjustment recovered the other 2.'),
 ('10   Signal','34 traces','All 726,240 samples matched. The traces require visual inspection.'),
 ('11   Stitching','8 of 8 completed','4 pairs needed vertical movement. All needed an X correction.'),
 ('SM   Identification','16 of 16 readings','The R24 V2 marker selected IT8DATA.it8 in both sequences.'),
 ('SM   Color','16 of 16 cycles','ALE was 2.061 for NTSC and 9.016 for sRGB. The limit was 20.')]):
 y=172+i*49
 if i%2==0:rect(L,y,D,49,ice)
 t(L+10,y+21,a,10.1,'b',nav);t(L+144,y+21,b,10.3,'b',teal)
 end=para(L+277,y+18,D-285,d,9.75,13.25)
 if end>y+49:print('TABLE',i,end)
seg(L,466,R,466)
t(L,492,'Did the settings carry over to the next stage?',12.3,'b',nav)
para(L,511,D,'After Test 11, the software retained the vertical adjustment. Going directly from Test 27 shifted A by up to 0.061 pixel relative to the other sequence. The horizontal correction and both color matrices matched in simulated memory.',10.65,15)
box(558,'Limits of the simulation','After adjustment, Test 9 passed all 520 combinations of position and scale. The lowest AB was 0.9727. At 0.120 mm of initial blur, all four extra controls stopped at step 13 of Test 27. Simulation cannot correct a physical acquisition fault.',88,True)
t(L,672,'Conditions and sources',11.5,'b',nav)
para(L,690,D,'The simulation ran original routines from SCANtest 02885 and Scanner Maintenance 02747 and parts of firmware 1335. Optics, movement, transport and writes were simulated. The light response and printed R24 still require measurement on the equipment.',9.9,13.6)
url(L,747,'HP  /  User guide, pp. 24 to 29',hp+'30')
url(297,747,'HP  /  Maximum media and scan widths','https://impredu.com/wp-content/uploads/2017/02/HP-PLOTTER-DESIGNJET-815-MFP.pdf#page=8')
url(L,768,'HP  /  Service manual, chapters 3 to 5',serv)
c.showPage()
head(9,'Fillable form','Service record','Complete this form in the PDF or by hand. Use one form per session. Record the on-screen message before repeating a test. Enter “N/A” for any check you skip.')
num=0
def entry(x,y,w,title,hh=24,limit=48):
 global num
 num+=1
 assert pm.stringWidth(title,'b',9.35)<=w,(title,w)
 t(x,y,title,9.35,'b',gray)
 c.acroForm.textfield(name='field%02d'%num,tooltip=title,x=x,y=H-y-hh-6,width=w,height=hh,borderWidth=.55,borderColor=C(line),fillColor=C('#F8FAFB'),textColor=C(nav),fontName='Helvetica',fontSize=10,maxlen=limit,fieldFlags='multiline' if hh>31 else '',forceBorder=True)
def fields(y,labels,cols):
 x=L
 for a,w in zip(labels,cols):
  entry(x,y,w,a,limit=max(8,int(w/6.2)));x+=w+10
 assert abs(x-10-R)<1
fields(164,['Date and time','Technician','Scanner serial number'],[112,199,D-331])
fields(219,['SCANtest','Maintenance','Firmware','Warm-up (min)','FireWire stable?'],[83,95,78,109,D-405])
band(267,'PREPARATION    /    RECORD PRINT DIMENSIONS AND GUIDE PLATE CONDITION')
fields(312,['815-01-R03  /  1,000 mm','815-02-R01  /  100 mm','815-03-R24  /  1,000 and 200 mm'],[149,149,D-318])
entry(L,366,D,'Guide plate reinstalled and latched at both ends, glass clean and holder checked',limit=81)
band(416,'READINGS    /    RECHECK THE TRANSITION IF IT IS NEAR THE LIMIT')
fields(460,['27  /  A and recheck','27  /  B and recheck','09  /  A','09  /  B','09  /  AB'],[114,114,75,75,D-418])
fields(515,['10  /  Trace observations','11  /  Vertical','11  /  Horizontal'],[237,113,D-370])
fields(570,['Scanner Maintenance reference','Final alignment and color message'],[208,D-218])
entry(L,626,D,'Fault, step, screenshot filename and action taken',60,225)
fields(726,['Test scan of a reference document','Technician’s decision and signature'],[217,D-227])
c.showPage();c.save()
out=fitz.open(tmp/'base.pdf');toc=[]
for j,ti in enumerate(['The three targets','Original guide plate','Bench setup','27 • Camera Adjustment Wizard','9, 10 and 11 • Diagnostics','9 • Checking the AB reading','Scanner Maintenance','Simulation results','Service record']):toc.append([1,ti,j+1])
out.set_toc(toc)
for pg,src,b in places:
 with fitz.open(art/(src+('.pdf' if draft else '_EN.pdf'))) as o:out[pg].show_pdf_page(fitz.Rect(b),o,0,overlay=True)
out.save(name,garbage=4,deflate=True,no_new_id=True);out.close()
with fitz.open(name) as o:
 assert len(o)==9 and len(o.get_toc())==9 and sum(len(p.get_links()) for p in o)==9
 for j,p in enumerate(o):
  assert abs(p.rect.width-W)<.01 and abs(p.rect.height-H)<.01
  p.get_pixmap(matrix=fitz.Matrix(1.15,1.15)).save(tmp/('pv'+str(j+1)+'.png'))
 assert len(list(o[-1].widgets()))==num==25
 print(name,os.stat(name).st_size,len(o),'pages, 9 bookmarks, 9 links,',num,'fields')
