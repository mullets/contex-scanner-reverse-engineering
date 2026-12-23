"""Compara as respostas da DLL ao recorte da arte e ao de uma digitalização antiga."""
from pathlib import Path
import argparse, hashlib, importlib.util, json, sys, gc
from PIL import Image
import numpy as np

cli = argparse.ArgumentParser(description=__doc__)
cli.add_argument('dll', type=Path)
cli.add_argument('tiff', type=Path)
cli.add_argument('saida', type=Path)
cli.add_argument('--modelo', type=Path, default=Path(__file__).resolve().parents[3])
a = cli.parse_args()
m = a.modelo.resolve()
pdf = m/'R08'/'CAMP_HD_Ultra_Full_Calibration_R08.pdf'
assert hashlib.sha256(pdf.read_bytes()).hexdigest()=='2af4aca94c16b14668b2563de621c2ff0f09f37929595e337fe05879216cf966'
with a.tiff.open('rb') as f:
    assert hashlib.file_digest(f,'sha256').hexdigest()=='cb641f65d2ecefc9c8deaf18e6b6e47cb73b5e2fe54b5fdb57c7964311eb131d'
spec = importlib.util.spec_from_file_location("ref_tiff",m/'R04'/'testes'/'carta.py')
ref = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ref)
# Mesma janela do estudo de cinza da R05. Y inicial é múltiplo de 16.
ref.X0, ref.Y0, ref.X1, ref.Y1 = 561,1200,5361,5400
foto, icc = ref.ler_tiff(a.tiff)
assert not icc
sys.path.insert(0,str(m/'R07'/'cor'))
from ensaios import entradas, executar, linear, rgb, fitz
img, tab, _ = entradas(a.dll)
rows = []
with fitz.open(pdf) as livro:
    for dpi in [200,300,400,600]:
        for origem, dados in [('R08',rgb(livro,dpi)), ('TIFF_historico',np.asarray(Image.fromarray(foto).resize((8*dpi,7*dpi),Image.Resampling.BOX)))]:
            for tipo, im in [('sem_conversao',dados),('hipotese_sRGB',linear(dados))]:
                item,_ = executar(img,tab,im,dpi,origem+'_'+tipo,{})
                v=item.get('verificacao') or {}
                row=dict(origem=origem,ppi=dpi,tratamento=tipo,sha256=hashlib.sha256(im.tobytes()).hexdigest(),
                         etapa=item['etapa'],retorno=item['codigo'],media76_108=v.get('ale'),media00_288=v.get('media00_288'))
                print(row,flush=True)
                rows.append(row)
                gc.collect()
a.saida.write_text(json.dumps(rows,ensure_ascii=False,allow_nan=False,indent=2)+'\n')
