"""Ensaio de regravação por Ghostscript. Descarta todos os PDFs intermediários."""
import argparse
import csv
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

import numpy as np
import pymupdf
from pypdf import PdfReader

MODOS = ('LeaveColorUnchanged', 'UseDeviceIndependentColor', 'RGB', 'Gray', 'CMYK')


def exigir(ok, motivo):
    if not ok:
        raise ValueError(motivo)


def regravar(gs, origem, destino, modo):
    args = [gs, '-dSAFER', '-dBATCH', '-dNOPAUSE', '-sDEVICE=pdfwrite',
            '-dAutoRotatePages=/None', '-sColorConversionStrategy='+modo,
            '-sOutputFile='+str(destino)]
    args.extend(['-f', str(origem.resolve())] if origem else ['-c', 'showpage'])
    p = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       timeout=120, text=True, errors='replace', check=True)
    log = p.stdout.lower()
    return {'aviso_cmap': 'a cmap has too many code maps' in log,
            'aviso_reparacao': 'errors that were repaired or ignored' in log,
            'aviso_cidfmap': 'the map file cidfmap was not found' in log}


def blocos(src):
    contagens = []
    for pg in PdfReader(src).pages:
        for objeto in pg['/Resources']['/Font'].values():
            fonte = objeto.get_object()
            if '/ToUnicode' in fonte:
                corpo = fonte['/ToUnicode'].get_data()
                contagens.extend(int(k) for k in re.findall(rb'(\d+)\s+beginbfchar', corpo))
    return {'maior_bloco_bfchar': max(contagens or [0]), 'entradas_bfchar': sum(contagens)}


def ler_estrutura(src):
    doc = PdfReader(src)
    exigir(len(doc.pages) == 1, 'Número de páginas inesperado')
    p = doc.pages[0]
    dimensoes = [round(float(v)*25.4/72, 5) for v in (p.mediabox.width, p.mediabox.height)]
    prefs = doc.trailer['/Root'].get('/ViewerPreferences')
    escala = str(prefs.get_object().get('/PrintScaling', 'ausente')) if prefs else 'ausente'
    espacos = {}
    for k, v in p['/Resources'].get('/ColorSpace', {}).items():
        arr = v.get_object()
        if arr[0] == '/Lab':
            espacos[k] = 'Lab_nativo'
        elif arr[0] == '/ICCBased':
            sig = arr[1].get_object().get_data()[16:20]
            if sig == b'Lab ':
                espacos[k] = 'ICCBased_Lab'
    cores = []
    pilha = []
    ativo = None
    for args, op in p.get_contents().operations:
        if op == b'q':
            pilha.append(ativo)
        elif op == b'Q':
            ativo = pilha.pop()
        elif op == b'cs':
            ativo = espacos.get(args[0])
        elif op in (b'k', b'g', b'rg'):
            ativo = None
        elif ativo and op in (b'scn', b'sc'):
            cores.append(list(map(float, args)))
    return {'largura_mm': dimensoes[0], 'altura_mm': dimensoes[1], 'rotacao': p.rotation,
            'PrintScaling': escala, 'espaco_Lab': ','.join(sorted(set(espacos.values()))) or 'ausente',
            'comandos_Lab': len(cores)}, np.asarray(cores)


def pixels(src, posicoes, matriz):
    with pymupdf.open(src) as doc:
        pg = doc[0]

        def amostrar(lim, pontos, dpi):
            pix = pg.get_pixmap(dpi=dpi, clip=pymupdf.Rect(*lim)*(72/25.4),
                                colorspace=pymupdf.csRGB, alpha=False)
            img = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, 3)
            xx, yy = (np.asarray(pontos)*dpi/25.4 - [pix.x, pix.y]).astype(int).T
            return np.array([np.median(img[y-2:y+3, x-2:x+3], axis=(0, 1)) for x, y in zip(xx, yy)])

        chart = amostrar((40, 65, 210, 175), posicoes, 150)
        m = [[955.5+(c+.5)*1.5, 64.5+(r+.5)*1.5] for r in range(20) for c in range(40)]
        marker = amostrar((954, 63, 1017, 96), m, 300).mean(axis=1)
        bits = marker < 128
        return chart, int(np.sum(bits == matriz))


def executar(raiz, pasta, anterior, gs):
    origem, = raiz.glob('*Full_Calibration*.pdf')
    a4, = (raiz/'testes').glob('*A4*.pdf')
    with (raiz/'dados'/'posicoes.csv').open(encoding='utf-8') as f:
        pos = {r['ID']: (float(r['centro_x_mm']), float(r['centro_y_mm'])) for r in csv.DictReader(f)}
    bits = np.array(list(''.join((raiz/'dados'/'marcador.txt').read_text().split()))) == '1'
    exigir(len(pos) == 288 and bits.size == 800, 'Grade de referência incorreta')
    original, labs = ler_estrutura(origem)
    rgb, certos = pixels(origem, list(pos.values()), bits)
    exigir(certos == 800 and labs.shape == (290, 3), 'Referência incorreta')
    resumo = {'Ghostscript': subprocess.check_output([gs, '--version'], text=True).strip(),
              'MuPDF': pymupdf.VersionFitz, 'entrada': origem.name, 'origem': original,
              'referencia_marcador': certos, 'diagnosticos': {}, 'rotas': []}
    campos = {'ID': list(pos)}
    with TemporaryDirectory() as temp:
        tmp = Path(temp)
        branco = regravar(gs, None, tmp/'branco.pdf', MODOS[0])
        resumo['diagnosticos']['branco_sem_documento'] = branco
        for arq in (origem, a4, *anterior):
            aviso = regravar(gs, arq, tmp/('controle_'+arq.name), MODOS[0])
            resumo['diagnosticos'][arq.name] = dict(**blocos(arq), **aviso)
        for modo in MODOS:
            novo = tmp/(modo+'.pdf')
            aviso = regravar(gs, origem, novo, modo)
            meta, lab = ler_estrutura(novo)
            copia, ok = pixels(novo, list(pos.values()), bits)
            delta = np.abs(copia-rgb)
            por_campo = delta.max(1).astype(int)
            campos[modo] = por_campo.tolist()
            preserva = lab.shape == labs.shape
            resumo['rotas'].append(dict(modo=modo, **meta, **aviso,
                modulos_corretos=ok,
                trios_Lab_exatos_na_ordem=int(np.all(lab == labs, axis=1).sum()) if preserva else None,
                diferenca_maxima_componente_Lab=round(float(np.max(abs(lab-labs))), 6) if preserva else None,
                centros_RGB_distintos=int((por_campo > 0).sum()),
                maior_diferenca_canal=int(delta.max()), id_maior_diferenca=list(pos)[por_campo.argmax()],
                erro_absoluto_medio_canal=round(float(delta.mean()), 6)))
    pasta.mkdir(parents=True, exist_ok=True)
    with (pasta/'rotas_gs.json').open('x', encoding='utf-8') as f:
        json.dump(resumo, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write('\n')
    with (pasta/'rotas_gs.csv').open('x', encoding='utf-8', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(campos)
        w.writerows(zip(*campos.values(), strict=True))
    print(json.dumps(resumo, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--raiz', type=Path, default=Path(__file__).resolve().parents[1])
    cli.add_argument('--destino', type=Path, required=True)
    cli.add_argument('--gs', default='gs')
    cli.add_argument('--anteriores', type=Path, nargs='*', default=[])
    args = cli.parse_args()
    executar(args.raiz, args.destino, args.anteriores, args.gs)
