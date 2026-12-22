"""Recria o controle M01 sem importar o CSV do M02."""
from pathlib import Path
import tempfile,shutil,sys,os
here=Path(__file__).resolve().parent
base=here/'kit9'
sys.path.insert(0,str(base))
assert not (base/'baseline.csv').exists()
with tempfile.TemporaryDirectory(dir=here,prefix='referencia_') as tmp:
    p=Path(tmp)
    (p/'orig02885').symlink_to((base/'orig02885').resolve(),target_is_directory=True)
    os.chdir(p)
    import medir_M01 as m
    m.ESTADOS=Path('../replica')
    m.executar()
    shutil.copyfile('leituras.csv',base/'baseline.csv')
    os.chdir(here)
