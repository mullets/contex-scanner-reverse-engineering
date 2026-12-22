"""Controles de resposta à luz com a mesma geometria. Somente simulação."""
from ensaio import *
if __name__=='__main__':
 r=next(jobs("todos"))
 assert r[0]=="050pp"
 with (OUT/"curvas.jsonl").open("w") as f:
  for nome in ["direto","papel","pot22"]:
   rec=cadeia(r,modelo=nome)
   print(json.dumps(rec),file=f,flush=True)

