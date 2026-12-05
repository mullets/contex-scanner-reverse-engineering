import struct,pickle,bisect
b=open('/home/claude/fw/out/6G_1094.bin','rb').read()
ram=pickle.load(open('/home/claude/fw/out/rammap.pkl','rb'))
keys=sorted(ram)
def s(a):
    j=bisect.bisect_right(keys,a)-1
    if j>=0 and a<keys[j]+len(ram[keys[j]]): return ram[keys[j]][a-keys[j]:].split('\x00')[0]
    return None
T=0x4C32F4-0x400000-0x20000
rows=[]
i=0
while True:
    e=struct.unpack_from('<5I',b,T+i*20)
    rows.append((i,)+e)
    i+=1
    if i>400: break
if __name__=='__main__':
    for r in rows[:300]:
        print(r[0],hex(r[1]),[hex(x) for x in r[2:]],repr(s(r[1])))
