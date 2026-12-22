import csv,ast
def rows(f):
 with open(f+'.csv') as h:return list(csv.DictReader(h))
a,b,c,d=map(rows,['inicio','natural','ciclos','fios'])
assert list(map(len,[a,b,c,d]))==[112,19,26,26]
for r in a+b:
 assert r['chamadas']==r['comparacoes'] and r['chegou_a8b0']=='0' and r['erro']=='1' and r['continuou']=='0'
 assert all(i==v==0 and j==10680 and z==64 and k>0 for i,x,j,y,v,k,z in ast.literal_eval(r['rastreio']))
for group in (a,b,c):
 t=[r for r in group if r['perfil'].startswith('R03')]
 print(len(t),sum(int(r['comparacoes']) for r in t))
assert sum(r['proximaEtapa']=='14' for r in c if r['perfil'].startswith('R03'))==13
assert all(r['hostA']=='20' for r in d)
