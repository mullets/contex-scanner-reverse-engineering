"""Cria somente entradas e código. Não importa nenhum resultado da execução M02."""
from pathlib import Path
import shutil,sys
raiz=Path(__file__).resolve().parent
fonte=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else raiz.parent.parent/'ab2'
pastas=['serie9','serie27','re27','kit9','kit27','replica','primeiro']
for p in pastas:assert not (raiz/p).exists()
for p in [*fonte.glob('*'),*(a for d in pastas for a in (fonte/d).glob('*')),fonte/'kit'/'815-01-R03.pdf',fonte/'kit'/'815-02-R01.pdf']:
    dst=raiz/p.relative_to(fonte)
    privados={'1335ff.bin','CAMP_HP815_4200_Contex_R20.pdf','CAMP_HP815_Ajuste_Optico_R03.pdf',
              'CAMP_HP815_Foco_R01.pdf','G6C2W42_OpticalAdjustpattern.CON','cd2','orig','orig02885','hashes.txt'}
    if p.name in privados:
        dst.parent.mkdir(parents=True,exist_ok=True)
        dst.symlink_to(p.resolve(strict=True),target_is_directory=p.is_dir())
    elif p.name=='vetorial.py' or (p.suffix=='.py' and p.parent!=fonte) or p.parent.name=='kit':
        dst.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(p,dst)
for p in pastas:
    assert not any((raiz/p).glob('*.csv')) and not any((raiz/p).glob('*.json'))
print('Pastas de resultados limpas.')
