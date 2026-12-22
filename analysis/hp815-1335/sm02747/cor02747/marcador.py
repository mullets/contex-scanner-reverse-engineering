from entrada import *
import csv
def run(rev,caso,jan=None):
 s=SM()
 u=s.u
 for pc in range(0x447150,0x447f51,0x80):s.call(pc,until=pc+14)
 s.call(0x40c370,ecx=o+0x4f0)
 stp=top-0x4000;frame=stp+0x1800;out=0x730000;img=0x1400000
 if jan is None:
  path=Path('..')/('alvo' if rev>20 else '.')/{1:'CAMP_HP815_Foco_R01.pdf',3:'CAMP_HP815_Ajuste_Optico_R03.pdf'}.get(rev,'CAMP_HP815_4200_Contex_R%d.pdf'%rev)
  if rev in (1,3):assert sha(path.read_bytes())=={1:'85141b9762e13de557f55a46f309d8a14af2132cebcc54137d56b572e5320049',3:'0d46d354f050f8475ec1d3fabe2166937d50f000f84e04525ff8a30b46faa44c'}[rev]
  else:pane(rev)
  with fitz.open(path) as d:
   p=d[0].get_pixmap(dpi=200,colorspace=fitz.csGRAY)
   a=np.full((1600,1600),255,'u1')
   x=(p.width-8400)//2+6800
   a[:min(p.height,1600)]=np.frombuffer(p.samples,'u1').reshape(p.height,p.width)[:1600,x:x+1600]
 else:a=jan
 if caso=='comprimido':a=(60+.52*a).astype('u1')
 if caso=='branco':a[:]=255
 s.w(frame+8,out);s.write(img,a.tobytes());s.w(o+0x14f8,a.size,a.size,img);s.w(o+0x1518,1600,1600,a.shape[0]);s.w(o+0x1528,200,1)
 def liberar(u,p,n,d):
  sp=s.get(SP);s.set(PC,s.r(sp));s.set(SP,sp+4)
 u.hook_add(UC_HOOK_CODE,liberar,begin=0x425b00,end=0x425b00)
 for reg,v in [(SP,stp),(UC_X86_REG_ESI,o),(UC_X86_REG_EBP,frame)]:s.set(reg,v)
 def seg(a,b):
  u.emu_start(a,b,timeout=8000000)
  s.check()
  assert s.get(PC)==b,hex(s.get(PC))
 try:seg(0x423da3,0x424877)
 except:
  print(hex(s.get(PC)),s.log[-6:]);raise
 row=[rev,caso,s.r(o+0x1678),s.r(o+0x4f4),s.string(o+0x4fc).decode(),*s.dd(o+0x560,6)]
 if s.r(o+0x4f4)==2:
  w=0x710000;s.w(w+0x1c08,o);s.set(UC_X86_REG_EBP,w);s.set(AX,0);s.set(SP,stp)
  seg(0x43fe52,0x440185)
  row+=[int(s.get(AX)==o)]
 else:row+=[0]
 if jan is None:print(row,s.log[-4:])
 return row
if __name__=='__main__':
 with open('marcador.csv','w') as f:
  w=csv.writer(f);w.writerow('rev caso T versao ref Lw aw bw Lb ab bb ramo_440185'.split())
  for rev in (22,20,23,24,3,1):
   for caso in ['nominal','comprimido','branco']:w.writerow(run(rev,caso))
