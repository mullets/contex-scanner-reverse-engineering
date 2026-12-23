"""Read only audit of included IT8 text tables. D50 XYZ->Lab check; not calibration approval."""
from pathlib import Path
import sys, csv, re, hashlib, statistics, math, shlex
root=Path(sys.argv[1]); out=Path(sys.argv[2]); rows=[]
for p in sorted(root.glob('*')):
 if p.suffix.lower()!='.it8':continue
 txt=p.read_text(encoding='latin1')
 def value(key): 
  m=re.search(r'^'+key+r'\s+(.+)$',txt,re.M); return m.group(1).strip().strip('"') if m else ''
 def block(key):return re.search(r'BEGIN_'+key+r'\s*\n(.*?)\nEND_'+key,txt,re.S).group(1)
 try:
  cols=block('DATA_FORMAT').split(); data=[shlex.split(s) for s in block('DATA').splitlines() if s.strip() and not s.strip().startswith('#')]
  declared=int(value('NUMBER_OF_SETS')); fields=int(value('NUMBER_OF_FIELDS')); valid=len(data)==declared and len(cols)==fields and all(len(x)==fields for x in data)
  errs=[]
  for d in data:
   item=dict(zip(cols,d))
   if all(x in item for x in ['XYZ_X','XYZ_Y','XYZ_Z','LAB_L','LAB_A','LAB_B']):
    X,Y,Z=[float(item[k]) for k in ['XYZ_X','XYZ_Y','XYZ_Z']]; L,a,b=[float(item[k]) for k in ['LAB_L','LAB_A','LAB_B']]
    def f(t):return t**(1/3) if t>(6/29)**3 else t/(3*(6/29)**2)+4/29
    fx,fy,fz=[f(x/y) for x,y in zip([X,Y,Z],[96.42,100,82.49])]
    errs.append(math.dist([116*fy-16,500*(fx-fy),200*(fy-fz)],[L,a,b]))
  rows.append(dict(file=p.name,manufacturer=value('MANUFACTURER'),descriptor=value('DESCRIPTOR'),prod_date=value('PROD_DATE'),serial=value('SERIAL'),declared_sets=declared,actual_sets=len(data),declared_fields=fields,actual_fields=len(cols),unique_ids=len(set(x[0] for x in data)),structure_ok=valid,d50_check_samples=len(errs),d50_mean_deltaE76=round(statistics.mean(errs),4) if errs else '',d50_max_deltaE76=round(max(errs),4) if errs else '',sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
 except Exception as e:
  rows.append(dict(file=p.name,structure_ok=False,error=str(e)))
fields=list(dict.fromkeys(k for r in rows for k in r))
with out.open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
print('files',len(rows),'structural passes',sum(r['structure_ok'] for r in rows),'sets',sum(r.get('actual_sets',0) for r in rows),'unique ids',sum(r.get('actual_sets',0)==r.get('unique_ids',-1) for r in rows))
print('manufacturers:',sorted(set(r.get('manufacturer','') for r in rows))); print('set counts',sorted(set(r.get('actual_sets',0) for r in rows)))
for r in rows:
 if not r['structure_ok']:print(r)
print('D50 maximum per-file delta E range',min(r['d50_max_deltaE76'] for r in rows if isinstance(r.get('d50_max_deltaE76'),float)),max(r['d50_max_deltaE76'] for r in rows if isinstance(r.get('d50_max_deltaE76'),float)))
