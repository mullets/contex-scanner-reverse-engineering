"""Sequential *independent* lab harness using original x86 routines.
Not the native OnNext wizard or a Windows run. No physical device or writes.
"""
import sys,json,subprocess
from pathlib import Path
import numpy as np
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here.parent/'R10'),str(here.parent/'R11')]
from marker_native import run as mark,window as mw
from it8_native import run as it8,window as iw
from native_color import run as color,reference
from transport_native import test as bus
exe,pdf,ref,out=sys.argv[1:]
results={'status':'independent lab replay; final OEM wizard certification blocked','stages':[],'hardware':False,'write':False}
def stage(n,method,data):
 results['stages'].append(dict(stage=n,method=method,data=data))
 Path(out).write_text(json.dumps(results,indent=2))
 print(n,method,flush=True)
t=bus(exe,'nominal',True,True,0)
stage('prontidao e transporte','wrappers nativos / respostas sinteticas',t)
assert t['results']['ready']==0 and t['results']['scan']==0
m=mark(exe,mw(pdf,1600));stage('identificacao','detector x86 original',m);assert m['identified']
a=it8(exe,iw(pdf,203.2,200,.67*25.4,25.4),200);stage('extracao 288 RGB','amostragem x86 original',a);assert a['ok']
x=np.array(a['patches']);subprocess.run([sys.executable,str(here.parent/'R11'/'sensor_model.py'),pdf,str(Path(out).with_name('sensor_r12.json'))],check=True)
stage('branco preto ganho cinza registro','modelo independente',json.load(open(Path(out).with_name('sensor_r12.json'))))
for mode,label in [(0,'NTSC'),(1,'sRGB')]:
 n=color(exe,reference(ref),x,mode)
 assert n['datasets']==288 and n['fault'] is None
 M=np.array(n['object_doubles'][:9]).reshape(3,3)
 q=color(exe,reference(ref),np.clip(x@M.T,0,255),mode)
 stage('calculo e reaquisicao '+label,'matriz e Delta E OEM x86; pixels simulados',dict(matrix=M.tolist(),mean_before=n['mean_delta_E'],mean_after=q['mean_delta_E'],fault=q['fault'],physical_threshold=None))
stage('final','BLOQUEADO',dict(reason='Sem medicao fisica, tolerancia OEM ou fluxo MFC integral; nao gravar parametros.',approved=False))
