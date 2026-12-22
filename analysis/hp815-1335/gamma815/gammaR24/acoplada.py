from ensaio import *
icc=Path("CAMP_HP815_4200_Contex_R24_sRGB.pdf")
assert sha(icc.read_bytes())==json.loads(Path("perfil.json").read_text())['arquivo']
def lote():
 args=[]
 for base in (PDF,icc):
  args+=grupos(424,pdf=base,branco='FA02')
 return args
if __name__=='__main__':
 if 'variar' in sys.argv:
  jobs=[grupos(424,curva=c,branco='FA02')[0] for c in ['direto','dupla','pot22','papel','menos10','mais10']]
  jobs+=[grupos(424,branco='FA02',invertida=True)[0],grupos(424,branco='FA02',ini=7)[0]]
  serie('variar',jobs,3)
 else:serie('acoplada',lote(),4)
