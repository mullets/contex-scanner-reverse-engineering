import re,collections,json
b=open('/home/claude/fw/out/6G_1094.bin','rb').read()[:0xD6A9A]
base=0x20000
res=collections.defaultdict(lambda: collections.defaultdict(list))
def kind(nxt):
    if nxt[:1]==b'\xec': return 'in8'
    if nxt[:2]==b'\x66\xed': return 'in16'
    if nxt[:1]==b'\xed': return 'in32'
    if nxt[:1]==b'\xee': return 'out8'
    if nxt[:2]==b'\x66\xef': return 'out16'
    if nxt[:1]==b'\xef': return 'out32'
    return 'ref'
for m in re.finditer(rb'\x66\xBA(..)',b,re.S):
    p=int.from_bytes(m.group(1),'little')
    res[p][kind(b[m.end():m.end()+3])].append(base+m.start())
for m in re.finditer(rb'\xBA(..)\x00\x00',b,re.S):
    if b[m.start()-1]==0x66: continue
    p=int.from_bytes(m.group(1),'little')
    res[p][kind(b[m.end():m.end()+3])].append(base+m.start())
out={}
for p in sorted(res):
    out[p]={k:v for k,v in res[p].items()}
json.dump({str(k):v for k,v in out.items()},open('ports3.json','w'))
sel=[p for p in out if p<0xF000]
print(len(out),'distinct ports;', len(sel),'below 0xF000')
for p in sel:
    d=out[p]; tot=sum(len(v) for v in d.values())
    print('%04X n=%3d %s  e.g. %s'%(p,tot,{k:len(v) for k,v in d.items()},' '.join('%X'%x for x in sorted(sum(d.values(),[]))[:5])))
