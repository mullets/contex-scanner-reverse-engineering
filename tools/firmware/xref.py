import sys,struct
p=sys.argv[1]; base=int(sys.argv[2],16); tgt=int(sys.argv[3],16)
b=open(p,'rb').read()
res=[]
for i in range(len(b)-5):
    if b[i]==0xE8:
        rel=struct.unpack_from('<i',b,i+1)[0]
        if base+i+5+rel==tgt: res.append(base+i)
print('callers of %X:'%tgt,' '.join('%X'%x for x in res))
