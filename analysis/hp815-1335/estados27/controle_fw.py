from firmware import FW
from linhas import calculate
from bus import *
import csv
with open("estados27/controle_fw.csv","w") as fp:
 w=csv.writer(fp)
 w.writerow('opcao83_04 janela_especial seletor scan tarefa modo inicioA fimA inicioB fimB amostrasA amostrasB bytesA bytesB ff02'.split())
 for flag in [0,1]:
  for opt in [0,1]:
   for variant in [2,1]:
    for scan in [253,252]:
     f=FW()
     a=f.send(131,4,bytes([flag]),bytes.fromhex('2a008300000400000100'))
     z=calculate(f,scan=scan,variant=variant,option=opt)
     data=f.sizes(bytes.fromhex('2800ff00000200000800'))
     assert list(S.unpack('>4H',data))==z[13:15]+[0,0]
     assert a[3]==10004+30*flag
     assert z[11:13]==[9038 if opt else 10680]*2
     w.writerow([flag,opt,variant,*z[:3],*a[:4],*z[11:15],data.hex()])
