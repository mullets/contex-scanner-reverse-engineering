"""Ensaios reprodutíveis do marcador, em coordenadas físicas da prova.

Execute python testes/marcador.py [--tiff referencia.tif]. As perturbações
são simulações numéricas sobre a região do PDF renderizada a 300 ppi.
A leitura não corrige escala, rotação ou centro. Os limiares observados
dependem do algoritmo e não são tolerâncias de fabricação nem do scanner.
O TIFF é opcional e deve ser o de referência em seu enquadramento original.
"""
import argparse
from contextlib import redirect_stdout, redirect_stderr
import csv
import io
import json
import math
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
import pymupdf
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
BARS = [0, 1, 18, 19]
SEED = 220702


def ensure(condition, message):
    if not condition:
        raise RuntimeError(message)


def numeric_failures(words):
    """Controles das 32 meias linhas, independentes do leitor da CAMP."""
    v = words[..., 2:18, :].reshape(words.shape[:-2] + (32, 20))
    count = v[..., :16].sum(axis=-1, dtype=np.int32)
    observed = v[..., 16:] @ np.array([8, 4, 2, 1])
    return np.sum(np.maximum(0, count-1) != observed, axis=-1)


def pairs(reference):
    """Varredura exata de todos os pares de posições em lotes pequenos."""
    a, b = np.triu_indices(800, 1)
    total = 0
    hidden = 0
    for start in range(0, len(a), 2048):
        x, y = a[start:start+2048], b[start:start+2048]
        samples = np.tile(reference.ravel(), (len(x), 1))
        positions = np.arange(len(x))
        samples[positions, x] ^= True
        samples[positions, y] ^= True
        results = samples.reshape((-1, 20, 40))
        ensure(np.all((results != reference).sum(axis=(1,2)) == 2), 'Pares')
        passes = numeric_failures(results) == 0
        total += int(passes.sum())
        hidden += int((passes & results[:, BARS].all(axis=(1,2))).sum())
    return dict(pares=len(a), sem_alerta_dos_controles=total,
                sem_alerta_dos_controles_e_barras=hidden)


def execute(reader, argv, reference):
    """Usa o mesmo caminho de entrada e o mesmo código de saída da CLI."""
    out = io.StringIO()
    with patch.object(sys, 'argv', ['ler_folha.py', *argv, '--matriz']), \
            redirect_stdout(out), redirect_stderr(out):
        try:
            code = reader.main()
        except SystemExit as ex:
            code = ex.code
    if code == 2:
        return code, None, None, None
    lines = re.findall(r'^[01]{40}$', out.getvalue(), re.M)
    ensure(len(lines) == 20, 'Saída ilegível do leitor')
    bits = np.array([list(s) for s in lines]) == '1'
    diff = int((reference != bits).sum())
    controls = int(numeric_failures(bits))
    bars = int((~bits[BARS]).sum())
    ensure(code == int(diff > 0), 'Código de saída não acompanha a matriz')
    ensure(reader.inteiro(bits[0]) == int(lines[0], 2), 'Conversão da primeira barra')
    with redirect_stdout(io.StringIO()):
        ensure(reader.ler_campos(bits) == controls, 'Divergência no controle de bits')
    return code, diff, controls, bars


def render(page, dpi, x, y):
    zone = pymupdf.Rect(*((72/25.4)*np.array([x-4, y-4, x+64, y+34])))
    pix = page.get_pixmap(clip=zone, colorspace=pymupdf.csGRAY, dpi=dpi, alpha=False)
    frame = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width).copy()
    roi = np.array([x, y, x+60, y+30])*dpi/25.4 - np.tile([pix.x, pix.y], 2)
    return frame, roi


def sweep(shot, reference, destination):
    report = {key: dict(total=0, rejeitados_pela_matriz=0, alertas_controle=0,
                        alertas_barras=0) for key in ['barra', 'dados', 'controle']}
    for row, col in np.ndindex(20, 40):
        altered = reference.copy()
        altered[row, col] ^= True
        part = 'barra' if row in BARS else ('controle' if col % 20 >= 16 else 'dados')
        # Padrão sintético sem interpolação, quatro pixels por módulo.
        raw = (255*(~altered).astype('uint8')).repeat(4, axis=0).repeat(4, axis=1)
        code, errors, controls, bars = shot(raw)
        ensure(code == 1 and errors == 1, f'Erro simples perdido em {row},{col}')
        ensure(controls == numeric_failures(altered), 'Controle inconsistente')
        report[part]['total'] += 1
        report[part]['rejeitados_pela_matriz'] += int(code == 1)
        report[part]['alertas_controle'] += int(controls != 0)
        report[part]['alertas_barras'] += int(bars != 0)
    return report


def stress(page, x, y, shot):
    rows = []
    def run(case, value, pixels, roi, dpi=300, required=None):
        code, diff, ctl, bars = shot(pixels, roi)
        rows.append(dict(ensaio=case, parametro=value, ppi=dpi, saida=code,
                         diferentes=diff, campos_com_erro=ctl, falhas_barras=bars))
        if required is not None:
            ensure(code == required, f'{case} {value} retornou {code}')
    for dpi in (50, 72, 96, 100, 150, 200, 254, 300, 400, 508, 600, 1200):
        run('base', dpi, *render(page, dpi, x, y), dpi=dpi, required=0)
    frame, roi = render(page, 300, x, y)
    px = 300/25.4
    center = (roi[:2] + roi[2:])[::-1]/2-.5
    for axis, direction in [('x', [1, 0, 1, 0]), ('y', [0, 1, 0, 1])]:
        for mm in (.1, .25, .5, .625, .70, .75, .8, .875, 1., 1.5):
            for sign in (-1, 1):
                tag = 'deslocamento_'+axis+'_mm'
                run(tag, mm*sign, frame, roi+np.array(direction)*px*mm*sign)
    for deg in (.25, .5, .75, 1, 1.25, 1.4, 1.5, 1.75, 2., 3., 5.):
        for sign in (-1, 1):
            a = math.radians(sign*deg)
            m = np.array([[math.cos(a), math.sin(a)], [-math.sin(a),math.cos(a)]])
            spun = ndimage.affine_transform(frame, m, offset=center-m@center,
                                            order=1, mode='constant', cval=255)
            run('giro_graus', sign*deg, spun, roi)
    for pct in (.25, .5, 1., 1.5, 2., 2.5, 3., 4., 5.):
        for sign in (-1, 1):
            m = np.eye(2)/(1+sign*pct/100)
            scaled = ndimage.affine_transform(frame, m, offset=center-m@center,
                                              order=1, mode='constant', cval=255)
            run('escala_variacao_pct', sign*pct, scaled, roi)
    for sigma in (.05, .1, .2, .3, .4, .5, .55, .6, .65, .7, .8, 1):
        run('desfoque_sigma_mm', sigma, ndimage.gaussian_filter(frame, px*sigma), roi)
    for radius in (1, 2, 3, 4, 5, 6, 7, 8, 9):
        for tag, filt in [('expansao',ndimage.minimum_filter),
                          ('retracao',ndimage.maximum_filter)]:
            run(tag+'_raio_px', radius, filt(frame, size=1+2*radius), roi)
    rng = np.random.default_rng(SEED)
    for sigma in (5, 15, 30, 50, 80):
        for i in range(5):
            noise = rng.normal(0, sigma, frame.shape)
            run('ruido_sigma_8bits_'+str(i+1), sigma, frame+noise, roi)
    for factor in (.75, .50, .25, .15, .10, .08, .05, .01, 0.):
        run('ganho_contraste', factor, 127+(frame.astype(float)-127)*factor, roi)
    for stroke in (1, 3, 5, 7, 9, 11, 15, 19):
        for shade, k in [('branco',255), ('preto',0)]:
            damaged = frame.copy()
            pos = int(roi[0]+14.5*1.5*px)
            damaged[:, pos-stroke//2:pos+1+stroke//2] = k
            run('risco_vertical_'+shade+'_px', stroke, damaged, roi)
    for case, altered in [('negativo',255-frame), ('vazio', np.full_like(frame,255))]:
        run(case,1,altered,roi,required=2)
    for case, altered in [('espelho_x',frame[:,::-1]), ('espelho_y',frame[::-1]),
                          ('giro_180',frame[::-1,::-1])]:
        run(case,1,altered,roi,required=1)
    run('area_fora',1,frame,[-1,0,60,30],required=2)
    run('area_pequena',1,frame,[0,0,39,19],required=2)
    return rows


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--raiz', type=Path, default=HERE.parent)
    cli.add_argument('--saida', type=Path, default=HERE)
    cli.add_argument('--pdf', type=Path)
    cli.add_argument('--x', type=float, default=955.5)
    cli.add_argument('--y', type=float, default=64.5)
    cli.add_argument('--tiff', type=Path, help='TIFF conhecido a 600 ppi, 26322 × 13992 px')
    args = cli.parse_args()
    sys.path.insert(0,str(args.raiz/'fonte'))
    import ler_folha as reader
    ref = reader.matriz_referencia(args.raiz/'dados'/'marcador.txt')
    ensure(int(ref.sum()) == 267 and numeric_failures(ref) == 0, 'Referência adulterada')
    pdf = args.pdf or next(args.raiz.glob('*Full_Calibration*.pdf'))
    results = dict(pdf=pdf.name, semente=SEED, tiff='nao executado')
    if args.tiff:
        actual = execute(reader, [str(args.tiff), '--folha-600'], ref)
        ensure(actual == (0,0,0,0), 'Marcador do TIFF divergente')
        results['tiff'] = dict(modulos=800, diferentes=actual[1], campos_com_erro=actual[2])
    with TemporaryDirectory() as tmp, pymupdf.open(pdf) as doc:
        sample = Path(tmp)/'ensaio.tif'
        def shot(arr, roi=None):
            buf = np.rint(np.clip(arr, 0, 255)).astype(np.uint8) if arr.dtype != np.uint8 else arr
            Image.fromarray(buf).save(sample, format='TIFF')
            argv = [str(sample)]
            if roi is not None:
                argv += ['--roi', *map(str, roi)]
            return execute(reader, argv, ref)
        results['inversao_individual_via_leitor'] = sweep(shot, ref, args.saida)
        results['inversao_dupla_matriz_em_memoria'] = pairs(ref)
        rows = stress(doc[0], args.x, args.y, shot)
    results['ensaios_do_pdf'] = len(rows)
    results['saida_0_1_2'] = {i:sum(r['saida']==i for r in rows) for i in range(3)}
    args.saida.mkdir(exist_ok=True, parents=True)
    with (args.saida/'marcador_ensaios.csv').open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    summary = json.dumps(results, indent=2, ensure_ascii=False)
    (args.saida/'marcador_resumo.json').write_text(summary+'\n',encoding='utf-8')
    print(summary)


if __name__ == '__main__':
    main()
