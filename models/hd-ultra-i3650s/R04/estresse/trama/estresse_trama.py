"""Extração da trama R04, simulação unidimensional periódica e controle opcional no TIFF.
Execute com Python 3.12 e dependências da R04. Não gera nem armazena imagens.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np
import pymupdf as fitz
import scipy
from scipy.ndimage import gaussian_filter1d, maximum_filter1d

PDF_SHA = "37eafa3967f1198c122f700db954971c2f975f34601bbe4a6726921a5d7f1b70"
PERIODOS = 25
FASES = 16
IMPRESSAO = (300, 600, 1200)
LEITURA = (150, 200, 300, 400, 600, 1200)
DESFOQUE = (0, 15, 30, 45, 60, 90, 120)
LIMIARES = (0.40, 0.50, 0.60)
MM = 72 / 25.4


def gravar(path, rows):
    with path.open('w', encoding='utf-8', newline='') as fp:
        w = csv.DictWriter(fp, fieldnames=list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def extrair(arq):
    sha = hashlib.sha256(arq.read_bytes()).hexdigest()
    if sha != PDF_SHA:
        raise ValueError('Execute o ensaio com o PDF Full Calibration R04 original.')
    xs, ws, perfis = [], [], {}
    resumo = dict(sha256=sha, mupdf=fitz.VersionFitz, pymupdf=fitz.VersionBind,
                  scipy=scipy.__version__, numpy=np.__version__)
    with fitz.open(arq) as doc:
        p = doc[0]
        for obj in p.get_drawings():
            if not (416 < obj['rect'].y0 / MM < 417 and 441 < obj['rect'].y1 / MM < 442):
                continue
            for op, a, b in obj['items']:
                assert op == 'l' and a.x == b.x and abs(abs(b.y-a.y)/MM-25.4) < .001
                xs.append(a.x / MM)
                ws.append(obj['width'] / MM)
        xs = np.sort(xs)
        passo = float((xs[-1]-xs[0]) / (len(xs)-1))
        largura = float(np.mean(ws))
        assert len(xs) == 3625 and abs(passo-.3048) < 1e-6
        assert np.max(abs(np.array(ws)-.1524)) < 1e-6
        erro = float(np.max(abs(xs-(np.arange(len(xs))+.25)*.3048)))
        assert erro < .001
        resumo.update(tracos=len(xs), passo_mm=round(passo, 7), largura_mm=round(largura, 7),
                      desvio_max_x_um=round(1000*erro, 4), amostras_mupdf={})
        # Divisão por período. Em cada setor, 25 ciclos ocupam um número inteiro de pixels.
        for dpi in IMPRESSAO:
            amostras = []
            for pos in [1, 72, 143]:
                a, b = pos * PERIODOS * .3048, (pos+1) * PERIODOS * .3048
                box = fitz.Rect(a*MM, 428*MM, b*MM, 429*MM)
                pix = p.get_pixmap(dpi=dpi, colorspace=fitz.csGRAY, alpha=False, clip=box)
                linha = np.frombuffer(pix.samples, 'u1').reshape(pix.height, pix.width)[pix.height//2]
                v = linha[round(a*dpi/25.4)-pix.x:round(b*dpi/25.4)-pix.x]
                assert len(v) == round(PERIODOS * passo * dpi / 25.4)
                amostras.append(v)
            v = amostras[1]
            dif = max(int(np.max(np.abs(u.astype(int)-v))) for u in amostras)
            assert v.min() < v.max()
            # O nível escuro observado define 1, o nível claro define 0.
            escuro = (float(v.max())-v)/(int(v.max())-int(v.min()))
            perfis['tons_'+str(dpi)] = (dpi, escuro)
            perfis['binario_'+str(dpi)] = (dpi, (escuro > .5).astype(float))
            resumo['amostras_mupdf'][dpi] = dict(minimo=int(v.min()), maximo=int(v.max()),
                diferenca_max_entre_setores=dif, n_px=len(v),
                sha256_centro=hashlib.sha256(v.tobytes()).hexdigest())
    return perfis, resumo


def canais(perfis, grade, info):
    # Controle vetorial com passo e largura recuperados do PDF, arredondados a 0,1 µm.
    escala = grade / 25.4
    passo = round(round(info['passo_mm'], 4) * escala)
    largura = round(round(info['largura_mm'], 4) * escala)
    assert passo == 2*largura
    yield 'vetor', (np.arange(PERIODOS * passo) % passo < largura).astype(float)
    for nome, (ppi, sinal) in perfis.items():
        assert grade % ppi == 0
        yield nome, np.repeat(sinal, grade//ppi)


def ler(s, ppi, grade):
    # Integral do sinal por pixel. As frações nas extremidades são exatas
    # para subcélulas de valor constante. A média é preservada em cada fase.
    passo = grade // ppi
    assert grade % ppi == 0 and len(s) % passo == 0
    n = len(s) // passo
    e = (np.arange(n+1)[None, :] + np.arange(FASES)[:, None]/FASES)*passo
    integral = np.r_[0., np.cumsum(np.r_[s, s[:passo]])]
    d = np.diff(np.interp(e, np.arange(len(integral)), integral), axis=1)/passo
    assert np.max(abs(d.mean(axis=1)-s.mean())) < 1e-10
    return np.round(d, 9)


def medir(d):
    # Transições claro -> escuro com fechamento circular. O limiar exato é claro.
    tot = []
    for t in LIMIARES:
        m = d > t
        tot.append((m & ~np.roll(m, 1, axis=1)).sum(axis=1))
    num = np.array(tot)
    c = num[1]
    amp = np.diff(np.percentile(d, [5, 95], axis=1), axis=0).ravel()
    return dict(n_min_50=int(c.min()), n_max_50=int(c.max()),
                fases_25_50=int(np.sum(c == PERIODOS)),
                fases_25_3_lim=int(np.sum(np.all(num == PERIODOS, axis=0))),
                fases_escuro_total_50=int(np.all(d > .5, axis=1).sum()),
                amp_min=round(float(amp.min()), 6), amp_med=round(float(np.median(amp)), 6),
                amp_max=round(float(amp.max()), 6))


def simular(perfis, grade, info):
    rows = []
    for modo, raw in canais(perfis, grade, info):
        for k in range(14):
            # Dilatação em cada borda. O incremento de 6,35 µm vale seis células a 24000 ppi.
            raio = k * 6 * (grade//24000)
            tinta = maximum_filter1d(raw, 2*raio+1, mode='wrap') if raio else raw
            ganho = round(raio*25400/grade, 2)
            if modo == 'vetor':
                assert abs(tinta.mean()-min(1, .5+2*ganho/304.8)) < 1e-10
            for sig in DESFOQUE:
                s = gaussian_filter1d(tinta, sig*grade/25400, mode='wrap', truncate=6.) if sig else tinta
                for ppi in LEITURA:
                    m = medir(ler(s, ppi, grade))
                    if modo == 'vetor' and k == 0 and sig == 0 and ppi >= 300:
                        assert m['fases_25_50'] == FASES
                    if modo == 'vetor' and k >= 12:
                        assert m['fases_escuro_total_50'] == FASES and m['amp_max'] == 0
                    rows.append(dict(entrada=modo, ganho_por_borda_um=ganho, sigma_um=sig,
                                     leitura_ppi=ppi, escuro_medio=round(float(s.mean()), 6), **m))
    return rows


def referencia(path, out):
    # O TIFF é opcional. A rotina irmã verifica a assinatura do TIFF e usa libtiff.
    if path.suffix.lower() in ('.tif', '.tiff'):
        sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'testes'))
        from geometria import abrir
        with TemporaryDirectory() as temp:
            dados = abrir(path, temp)
            ref = dados[round(420*600/25.4):round(439*600/25.4):8, 125:26000].copy()
            del dados
    else:
        with path.open('rb') as f:
            if hashlib.file_digest(f, 'sha256').hexdigest() != '75a83cc0fad9a0c10d52a71ae6c546cfc185f593a55ff58440bb01c4565951af':
                raise ValueError('Mapa de intensidade de referência divergente.')
        a = np.memmap(path, 'u1', mode='r', shape=(13992, 26322))
        ref = a[round(420*600/25.4):round(439*600/25.4):8, 125:26000].copy()
    rows = []
    for t in [96, 128, 138, 160]:
        m = ref < t
        n = (m[:, 1:] & ~m[:, :-1]).sum(axis=1)
        d = m.mean(axis=1)
        rows.append(dict(limiar=t, perfis=len(n), transicoes_min=int(n.min()),
                         transicoes_mediana=float(np.median(n)), transicoes_max=int(n.max()),
                         fracao_escura_min=round(float(d.min()), 6),
                         fracao_escura_mediana=round(float(np.median(d)), 6),
                         fracao_escura_max=round(float(d.max()), 6)))
    gravar(out/'referencia.csv', rows)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('pdf', type=Path)
    cli.add_argument('--saida', type=Path, required=True)
    cli.add_argument('--referencia', type=Path, help='TIFF conhecido ou mapa de intensidades')
    cli.add_argument('--convergencia', action='store_true', help='Repete a 48.000 ppi internos')
    args = cli.parse_args()
    out = args.saida
    out.mkdir(parents=True, exist_ok=True)
    perfis, resumo = extrair(args.pdf)
    rows = simular(perfis, 24000, resumo)
    assert len(rows) == 7*14*7*6
    gravar(out/'trama.csv', rows)
    resumo.update(periodos=PERIODOS, fases=FASES, grade_ppi=24000,
                  limiares=LIMIARES, combinacoes=len(rows), leituras=len(rows)*FASES)
    if args.convergencia:
        duplo = simular(perfis, 48000, resumo)
        assert len(duplo) == len(rows)
        comp = {}
        for k in list(rows[0])[4:]:
            delta = np.array([abs(a[k]-b[k]) for a,b in zip(rows, duplo, strict=True)])
            comp[k] = dict(max_diferenca=round(float(delta.max()), 7),
                           combinacoes_diferentes=int(np.count_nonzero(delta)))
        resumo['controle_48000_ppi'] = comp
    if args.referencia:
        referencia(args.referencia, out)
    (out/'trama.json').write_text(json.dumps(resumo, ensure_ascii=False, indent=2)+'\n', encoding='utf8')
    print(f"{len(rows)} combinações, {len(rows)*FASES} leituras em fase. Arquivos em {out}")


if __name__ == '__main__':
    main()
