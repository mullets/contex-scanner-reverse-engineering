import sys; sys.path.insert(0,"/home/claude/agents/mapa/work")
import re,collections,pickle,bisect,statistics
from capstone import Cs, CS_ARCH_X86, CS_MODE_32
b=open('/home/claude/fw/out/6G_1094.bin','rb').read(); base=0x20000
ram=pickle.load(open('/home/claude/fw/out/rammap.pkl','rb'))
md=Cs(CS_ARCH_X86,CS_MODE_32)
code=b[:0xD6A9A]
hits=collections.defaultdict(list)
pat=re.compile(r'^[\n\r]*([a-z]{3})(?:%c)? ')
# sweep by chunks, resync on failure
off=0;n=len(code)
while off<n:
    got=False
    for i in md.disasm(code[off:],base+off):
        got=True
        if i.mnemonic in('push','mov') and '0x' in i.op_str and not i.op_str.startswith(('dx','ax','al')):
            tok=i.op_str.split(',')[-1].strip()
            if tok.startswith('0x'):
                try:v=int(tok,16)
                except:continue
                t=ram.get(v)
                if t:
                    m=pat.match(t)
                    if m: hits[m.group(1)].append(i.address)
        last=i.address+i.size
    if not got: off+=1
    else: off=last-base
pickle.dump(dict(hits),open('prefix_hits.pkl','wb'))
for k,v in sorted(hits.items(),key=lambda kv:-len(kv[1])):
    if len(v)>=3:
        v.sort(); 
        print(k,len(v),'min %X p10 %X med %X p90 %X max %X'%(v[0],v[len(v)//10],v[len(v)//2],v[len(v)*9//10],v[-1]))
