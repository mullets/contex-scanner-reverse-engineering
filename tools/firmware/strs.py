import sys
f,lo,hi=sys.argv[1],int(sys.argv[2],16),int(sys.argv[3],16)
w=int(sys.argv[4]) if len(sys.argv)>4 else 120
for line in open(f,encoding='latin-1'):
    line=line.rstrip('\n')
    try: a=int(line.split()[0],16)
    except: continue
    if lo<=a<hi: print(line[:w])
