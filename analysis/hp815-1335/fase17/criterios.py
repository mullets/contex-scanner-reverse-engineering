"""Testes unitários da decisão. Não compartilha memória com o assistente."""
from motor import *
from itertools import product
import csv, ast
u=Uc(UC_ARCH_X86,UC_MODE_32)
u.mem_map(0x100000,0x200000,3)
u.mem_map(base,0x40000,3)
u.mem_write(base,raw[:0x35000])
u.mem_protect(base+4096,0x2e000,5)
u.mem_map(0x800000,0x1000,5)
u.mem_write(0x1003572c,b'log\0')
for i in (0x2f280,0x2f2c4):u.mem_write(base+i,S.pack('<I',0x800100))
u.mem_write(0x800100,b'\x31\xc0\xc3')
def test(z,last):
 u.mem_write(0x110010,S.pack('<7d',*z))
 res=[]
 for p in (0x100137b0,0x10013aa0,0x10013720):
  u.mem_write(0x200000,S.pack('<II',0x800000,last))
  for k,vv in [(UC_X86_REG_ESP,0x200000),(UC_X86_REG_ECX,0x110000),(UC_X86_REG_FPCW,895)]:u.reg_write(k,vv)
  u.emu_start(p,0x800000,count=4000)
  assert u.reg_read(UC_X86_REG_EIP)==0x800000
  res.append(u.reg_read(UC_X86_REG_EAX)&255)
 a,b,c,d,e,f,g=z
 expected=[a>=0 and b>=0 and 5<=a+b<=7 and abs(b-a)<=1 and 4<=c<=12 and 4<=d<=12 and abs(d-c)<=3,e>=.65 and (last or g<=.65 or f>=.75),a>=0 and b>=0 and 5.75<=a+b<=6.25]
 assert res==expected,(z,res,expected)
 return res
def suite():
 for x,y in product([-1,0,1,2,2.375,2.5,2.75,2.875,3,3.125,3.25,3.5,4,4.125],repeat=2):yield [x,y,8,8,.8,.8,0],0
 for x,y in product([-1,0,3.99,4,5,6,7,8,9,10,11,12,12.01],repeat=2):yield [3,3,x,y,.8,.8,0],0
 for e,f,g,last in product([.64,.65,.66],[.74,.75,.76],[.64,.65,.66],[0,1]):yield [3,3,8,8,e,f,g],last
if __name__=='__main__':
 folder=Path(__file__).parent
 with (folder/'limites.csv').open('w') as f:
  w=csv.writer(f)
  head='sw0 sw1 vp0 vp1 foco focoEmenda campo40 ultima faixa focoOK soma'.split()
  w.writerow(head)
  for z,k in suite():w.writerow([*z,k,*test(z,k)])
 print('Limites OK')
 with (folder/'testes.csv').open() as f,(folder/'decisao.csv').open('w') as h:
  w=csv.writer(h);w.writerow(['perfil','camera',*head])
  for row in csv.DictReader(f):
   for k,i,*z in [x for x in ast.literal_eval(row['logs']) if x[0]=='metrics']:
    w.writerow([row['perfil'],'AB'[i],*z,i,*test(z,i)])
 assert bytes(u.mem_read(base+4096,0x2e000))==raw[4096:0x2f000]
