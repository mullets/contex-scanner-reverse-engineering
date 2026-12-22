"""Confere a resolução específica de identificação antes da leitura IT8."""
from preparar import *
s=Assistente();s.abrir()
s.base()
s.set(SI,G)
s.w(G+0x1528,424,1)
s.w(s.get(SP)+0x54,0,0x40410000)
s.bloco(0x423b7e,0x41e5f3)
assert s.r(G+0x1528)==200
assert s.r(s.get(BP)+0x2c)==200 and s.r(s.get(BP)+0x28)==9
assert s.dd(s.get(BP)+8,4).tolist()==[34.,0.,8.,16.]
print('Pedido',s.r(G+0x1528),'ppi,',s.dd(s.get(BP)+8,4))
s.w(G+0x14fc,16*8*200*200);s.w(G+0x1518,1600,1600);s.w(G+0x152c,1)
s.set(SI,G);s.w(s.get(BP)+8,0x757000)
s.bloco(0x423da3,0x423e3a)
assert s.r(G+0x1520)==1600 and s.r(G+0x14fc)==1600**2
print('Após corte',s.r(G+0x1518),s.r(G+0x1520))
