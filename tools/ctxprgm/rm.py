import pickle,sys,struct,re
ram=pickle.load(open('/home/claude/fw/out/rammap.pkl','rb'))
pats=sys.argv[1:]
for a,s in sorted(ram.items()):
    for p in pats:
        if p.lower() in s.lower():
            print(hex(a),repr(s[:90]));break
