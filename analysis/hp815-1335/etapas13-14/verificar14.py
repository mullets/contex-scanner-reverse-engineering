import ast,csv
def rows(name):
 with open(name+'.csv') as h:return list(csv.DictReader(h))
a,b,c,d,e=map(rows,['controle','serie','percurso','origem','troca'])
assert list(map(len,(a,b,c,e)))==[12,8,8,3]
assert all(r['resposta']=='20' for r in a)
assert all(r['AL']=='0' and r['A1']=='10680' for r in a if r['perfil'] in ('0','255'))
assert all(ast.literal_eval(r['comandos']).count([9,19,0])==5 for r in e if r['perfil']!='papel')
assert all(r['etapas']=='[11, 12, 13]' and r['solicitada']=='19' for r in c if r['perfil'] in ('255','R03_blur','papel'))
for name in ['HP','R03']:
 t=next(r for r in c if r['perfil']==name)
 assert t['etapas']=='[11, 12, 14, 15, 17]' and t['sondas'].count('0x10034838')==2
 assert all(any(r['perfil']==name and r['pc']==pc and all(float(v)==-1 for v in list(r.values())[3:]) for r in d) for pc in ['0x1000c611','0x1000eb32','0x1000cbc0'])
print('OK')
