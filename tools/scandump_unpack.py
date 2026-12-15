import sys,os,re
f=sys.argv[1]; out=sys.argv[2]; os.makedirs(out,exist_ok=True)
d=open(f,'rb').read()
nl=d.index(b'\n'); i=nl+1; ents=[]; ptr=None
while True:
  j=d.index(b'\n',i); line=d[i:j].decode('latin1'); i=j+1
  k,v=line.split('=',1)
  if k=='DataPointer': ptr=int(v); continue
  ents.append((k,int(v)))
  if i>=ptr: break
p=ptr
for k,n in ents:
  open(os.path.join(out,k),'wb').write(d[p:p+n]); print(k,n); p+=n
print('end',p,'of',len(d))
