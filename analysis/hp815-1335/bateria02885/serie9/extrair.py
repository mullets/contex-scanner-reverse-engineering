"""Extrai os quatro componentes da build 02885 da segunda imagem de recuperação HP.
Uso: python extrair.py cd2.iso pasta_destino
Não substitui arquivos já existentes. Requer dissect.util.
"""
from pathlib import Path
from dissect.util.compression import lznt1
import mmap,hashlib,zlib,sys
CD2 = "9eed49ac3feab176c956ad479605513fa0e5d652a1a23928897b192c96f97fcd"
files = [
 ('Cam_Ajst.dll',86440142,204800,'cf27f0d4f5fde6a22b572c7d7557702ffe8f3842292195fb541e76d09d915dc5'),
 ('CamAdjWz.dll',88264802,262144,'2f9e734e07d9e7e021f2031c507e854494421bc58134e13741ccfb93044cd057'),
 ('SCANtst6.exe',88552838,122938,'dac5f2ff1a55f6d0599c6aecf187ac870e80b9e4c617717ef6dabd582c6e16b7'),
 ('SCANtst6.ini',88661750,10479,'30bb7b54391c918bfbb28d5d290c94c3754955e5cf17b821bc0a5ad9a4640ec9')]
def extract(b,i,size):
 raw=bytearray()
 while len(raw)<size+5000:
  obj=zlib.decompressobj()
  raw.extend(obj.decompress(b[i:i+65536]))
  if not obj.eof:raise ValueError(i)
  i+=65536-len(obj.unused_data)+2
 data=bytearray()
 j=start=0
 while len(data)<size:
  if data and len(data)%65536==0:
   j=start+((j-start+4095)//4096)*4096
   while raw[j]==14:j+=16
   if raw[j]==15:j+=10
   start=j
  if raw[j+1]>>4 not in [3,11]:raise ValueError(j)
  z=j+3+(int.from_bytes(raw[j:j+2],'little')&4095)
  data.extend(lznt1.decompress(bytes(raw[j:z])))
  j=z
 return bytes(data[:size])
if __name__=='__main__':
 dest=Path(sys.argv[2]) if len(sys.argv)>2 else Path('orig02885')
 with open(sys.argv[1] if len(sys.argv)>1 else 'cd2.iso','rb') as f, mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as b:
  if hashlib.sha256(b).hexdigest()!=CD2:raise ValueError('Imagem de recuperação diferente')
  dest.mkdir(exist_ok=True,parents=True)
  for name,i,size,digest in files:
   data=extract(b,i,size)
   if hashlib.sha256(data).hexdigest()!=digest:raise ValueError(name)
   path=dest/name
   if path.exists():
    if path.read_bytes()!=data:raise FileExistsError(path)
   else:
    with path.open('xb') as target:target.write(data)
   print(name,len(data),digest)
