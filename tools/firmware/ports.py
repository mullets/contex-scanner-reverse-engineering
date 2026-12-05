import sys, re, collections
p=sys.argv[1]; base=int(sys.argv[2],16)
b=open(p,'rb').read()
names={0xF4F8:'SIO0 RBR/TBR/DLL',0xF4F9:'SIO0 IER/DLH',0xF4FA:'SIO0 IIR',0xF4FB:'SIO0 LCR',0xF4FC:'SIO0 MCR',0xF4FD:'SIO0 LSR',0xF4FE:'SIO0 MSR',0xF4FF:'SIO0 SCR',
0xF8F8:'SIO1 RBR/TBR/DLL',0xF8F9:'SIO1 IER/DLH',0xF8FA:'SIO1 IIR',0xF8FB:'SIO1 LCR',0xF8FC:'SIO1 MCR',0xF8FD:'SIO1 LSR',0xF8FE:'SIO1 MSR',
0xF800:'PWRCON',0xF804:'CLKPRS',0xF820:'P1CFG',0xF822:'P2CFG',0xF824:'P3CFG',0xF826:'PINCFG',0xF830:'DMACFG',0xF832:'INTCFG',0xF834:'TMRCFG',0xF836:'SIOCFG',
0xF860:'P1PIN',0xF862:'P1LTC',0xF864:'P1DIR',0xF868:'P2PIN',0xF86A:'P2LTC',0xF86C:'P2DIR',0xF870:'P3PIN',0xF872:'P3LTC',0xF874:'P3DIR',
0xF020:'PIC master cmd',0xF021:'PIC master mask',0xF0A0:'PIC slave cmd',0xF0A1:'PIC slave mask',0xF040:'TMR0',0xF041:'TMR1',0xF042:'TMR2',0xF043:'TMRCON',
0xF480:'SSIOTBUF',0xF482:'SSIORBUF',0xF484:'SSIOBAUD',0xF486:'SSIOCON1',0xF488:'SSIOCON2',0xF48A:'SSIOCTR',
0xF4C0:'WDTRLDH',0xF4C2:'WDTRLDL',0xF4C4:'WDTCNTH',0xF4C6:'WDTCNTL',0xF4C8:'WDTRLDL?',0xF4CA:'WDTSTATUS',0x0022:'REMAPCFG'}
cnt=collections.defaultdict(list)
for m in re.finditer(rb'\x66\xBA(..)',b,re.S):
    v=int.from_bytes(m.group(1),'little')
    if v>=0xF000: cnt[v].append(base+m.start())
for m in re.finditer(rb'\xBA(..)\x00\x00',b,re.S):
    v=int.from_bytes(m.group(1),'little')
    if v>=0xF000 and b[m.start()-1]!=0x66: cnt[v].append(base+m.start())
for v in sorted(cnt):
    a=cnt[v]
    print('%04X %-18s n=%3d  %s'%(v,names.get(v,''),len(a),' '.join('%X'%x for x in a[:14])+(' ...' if len(a)>14 else '')))
