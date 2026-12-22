"""Compara os dois PDFs sem código com as leituras já registradas do kit."""
import csv,json
from pathlib import Path
import medir as m
m.KIT=Path('..')
m.R01='CAMP_HP815_Foco_R01.pdf'
m.R03='CAMP_HP815_Ajuste_Optico_R03.pdf'
if __name__=='__main__':
 nomes=[m.R03,m.R01]
 originais={n:m.sha((m.KIT/n).read_bytes()) for n in nomes}
 assert list(originais.values())==['0d46d354f050f8475ec1d3fabe2166937d50f000f84e04525ff8a30b46faa44c','85141b9762e13de557f55a46f309d8a14af2132cebcc54137d56b572e5320049']
 with open('leituras.csv',encoding='utf8') as f:
  dados=list(csv.reader(f))[1:]
 for row in dados:
  s,c,fase,cenario,geo=row[:5]
  result=m.medir(s,c,fase,json.loads(geo),cenario)
  assert [str(z) for z in result]==row
 print(len(dados),'registros idênticos, incluindo os hashes das linhas e os vereditos da DLL')
