"""Confronta o código da página R08 com as duas vistas publicadas da outra folha."""
import sys, json, argparse
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--jpg',help="JPEG do Open.NEXT. Na ausência de arquivo local, baixa a referência pública.")
p.add_argument('--modelo',type=Path,default=Path(__file__).resolve().parents[3])
a=p.parse_args()
sys.path.insert(0,str(a.modelo/'R07'/'r06'/'r05'/'externo'))
import confrontar as c
nome='CAMP_HD_Ultra_Full_Calibration_R08.pdf'
c.FONTES['pdf']=('https://raw.githubusercontent.com/mullets/contex-scanner-reverse-engineering/a91fe40a93c07cdbfc4be6a1f2ffc622b50b7730/models/hd-ultra-i3650s/R08/'+nome,'2af4aca94c16b14668b2563de621c2ff0f09f37929595e337fe05879216cf966')
d=c.executar(c.obter('pdf',str(a.modelo/'R08'/nome)),c.obter('jpg',a.jpg))
d['r08']=d.pop('r04')
print(json.dumps(d,indent=2,ensure_ascii=False))
