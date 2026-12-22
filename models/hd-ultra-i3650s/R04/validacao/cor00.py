"""Confere a relação XYZ/Lab, simula desvios e calcula ΔE00 de leituras reais.

A entrada é a tabela R220702 e a prova PDF da CAMP. Não acessa o scanner.
A opção --baixar-vetores consulta a Universidade de Rochester. Para execução
offline, forneça o arquivo de teste já baixado em --vetores.
"""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re
from urllib.request import urlopen

import numpy as np
from pypdf import PdfReader

VETORES = 'https://hajim.rochester.edu/ece/sites/gsharma/ciede2000/dataNprograms/ciede2000testdata.txt'
HASH = 'a00812548b8dacc2c76e07f77f16383dcc4398e84ea9640c8de602c35fca9163'
IDS = [f'{r}{c}' for r in 'ABCDEFGHIJKL' for c in range(1, 23)] + [f'GS{i}' for i in range(24)]
TODOS = IDS + ['W', 'B']


def validar(condicao, motivo):
    if not condicao:
        raise ValueError(motivo)


def de00(ref, teste):
    """CIEDE2000 com os três fatores paramétricos unitários. Último eixo L*, a*, b*."""
    l1, a1, b1 = np.moveaxis(np.asarray(ref, dtype=float), -1, 0)
    l2, a2, b2 = np.moveaxis(np.asarray(teste, dtype=float), -1, 0)

    def razao(c):
        return np.sqrt(c**7 / (c**7 + 25**7))

    c = (np.hypot(a1, b1) + np.hypot(a2, b2)) / 2
    g = (1 - razao(c)) / 2
    ap1, ap2 = (1+g)*a1, (1+g)*a2
    cp1, cp2 = np.hypot(ap1, b1), np.hypot(ap2, b2)
    h1 = np.where(cp1 == 0, 0, np.degrees(np.arctan2(b1, ap1)) % 360)
    h2 = np.where(cp2 == 0, 0, np.degrees(np.arctan2(b2, ap2)) % 360)
    neutro = (cp1 == 0) | (cp2 == 0)
    d, soma = h2-h1, h1+h2
    # Evita que ruído numérico no limite 180° selecione o ramo oposto.
    longo = np.abs(d) > 180 + 1e-12
    dh = np.where(neutro, 0, np.where(longo, d-np.sign(d)*360, d))
    hm = np.where(neutro, soma, np.where(longo, (soma+np.where(soma<360, 360, -360))/2, soma/2))
    dl, dc = l2-l1, cp2-cp1
    dH = 2*np.sqrt(cp1*cp2)*np.sin(np.radians(dh/2))
    lm, cm = (l1+l2)/2, (cp1+cp2)/2

    def cos(x):
        return np.cos(np.radians(x))

    t = 1 - .17*cos(hm-30) + .24*cos(2*hm) + .32*cos(3*hm+6) - .20*cos(4*hm-63)
    theta = 30*np.exp(-((hm-275)/25)**2)
    rt = -2*razao(cm)*np.sin(np.radians(2*theta))
    p = dl/(1+.015*(lm-50)**2/np.sqrt(20+(lm-50)**2))
    q = dc/(1+.045*cm)
    r = dH/(1+.015*cm*t)
    return np.sqrt(p*p + q*q + r*r + rt*q*r)


def referencia(texto):
    m = np.loadtxt(io.StringIO(texto))
    validar(m.shape == (34, 7) and np.isfinite(m).all(), 'Conjunto de vetores inválido')
    a, b = m[:, :3], m[:, 3:6]
    normal, invertido = de00(a, b), de00(b, a)
    erro = np.abs(normal - m[:, 6])
    validar(np.all(np.round(normal, 4) == m[:, 6]), 'ΔE00 divergiu da referência de Rochester')
    validar(np.allclose(normal, invertido, atol=1e-10, rtol=0), 'ΔE00 assimétrico')
    validar(np.all(de00(a, a) == 0), 'ΔE00 não nulo em pares idênticos')
    return {'fonte': VETORES, 'pares': len(m), 'iguais_a_quatro_decimais': len(m),
            'erro_maximo_absoluto': round(float(erro.max()), 9),
            'simetria_e_identidade': 'confirmadas nos pares de referência'}


def ler_entradas(it8, pdf):
    raw = it8.read_bytes()
    validar(hashlib.sha256(raw).hexdigest() == HASH, 'Arquivo IT8 diferente do R220702 de referência')
    linhas = raw.decode('ascii').splitlines()
    campos = linhas[linhas.index('BEGIN_DATA_FORMAT')+1].split()
    dados = linhas[linhas.index('BEGIN_DATA')+1:linhas.index('END_DATA')]
    mapa = {r[0]: tuple(map(float, r[1:])) for r in map(str.split, dados) if r}
    validar(set(IDS) == set(mapa) and len(campos) == 9, 'Formato IT8 inválido')
    tabela = np.array([mapa[k] for k in IDS])
    pagina = PdfReader(pdf).pages[0]
    wp = np.asarray(pagina['/Resources']['/ColorSpace']['/Lab8'][1]['/WhitePoint'], float)
    blocos = re.findall(r'%CAMP_(\w+)\s+/Lab8 cs ([0-9. -]+) scn',
                        pagina.get_contents().get_data().decode('latin1'))
    alvos = {tag: tuple(map(float, v.split())) for tag, v in blocos}
    validar(len(blocos) == len(TODOS) and set(TODOS) == set(alvos), 'Alvos PDF faltantes ou duplicados')
    prova = np.array([alvos[k] for k in TODOS])
    validar(np.array_equal(tabela[:, 3:6], prova[:288]), 'Os valores Lab do PDF divergiram do IT8')
    validar(np.allclose(wp, [.9642, 1., .8249], rtol=0, atol=1e-7), 'Branco inesperado')
    return tabela, prova, wp, campos


def xyz_lab(xyz, wp):
    v = xyz/wp
    t = np.where(v > (6/29)**3, np.cbrt(v), v/(3*(6/29)**2)+4/29)
    x, y, z = t.T
    return np.column_stack((116*y-16, 500*(x-y), 200*(y-z)))


def lab_xyz(lab, wp):
    l, a, b = lab.T
    y = (l+16)/116
    t = np.column_stack((y+a/500, y, y-b/200))
    return wp*np.where(t > 6/29, t**3, 3*(6/29)**2*(t-4/29))


def via_srgb(lab, wp):
    # Ida e volta aproximada pelo sRGB de 8 bits, com matriz adaptada a D50.
    matriz = np.array([[3.1338561, -1.6168667, -.4906146], [-.9787684, 1.9161415, .0334540],
                       [.0719453, -.2289914, 1.4052427]])
    lin = lab_xyz(lab, wp) @ matriz.T
    recortes = ((lin < 0) | (lin > 1)).any(axis=1)
    lin = lin.clip(0, 1)
    cod = np.where(lin <= .0031308, lin*12.92, 1.055*lin**(1/2.4)-.055)
    cod = np.rint(cod*255)/255
    dec = np.where(cod <= .04045, cod/12.92, ((cod+.055)/1.055)**2.4)
    return xyz_lab(dec @ np.linalg.inv(matriz).T, wp), int(recortes[:288].sum())


def numero(v):
    return round(float(v), 6)


def resumo(d):
    a = d[:288]
    r = {'media': numero(a.mean()), 'mediana': numero(np.median(a)),
         'p95': numero(np.percentile(a, 95)), 'maximo': numero(a.max()),
         'pior_id': IDS[a.argmax()] if a.max() > 0 else None}
    if len(d) == 290:
        r.update(W=numero(d[288]), B=numero(d[289]))
    return r


def ensaiar(tabela, prova, wp, campos):
    fonte = prova[:288]
    recon = xyz_lab(tabela[:, :3]/100, wp)
    l, a, b = fonte.T
    dif_c = np.abs(np.hypot(a, b) - tabela[:, 6])
    dif_h = np.abs((np.degrees(np.arctan2(b, a)) - tabela[:, 7] + 180) % 360 - 180)
    validar(max(dif_c.max(), dif_h.max()) <= .005 + 1e-12, 'C* ou h° divergente do arredondamento publicado')
    validar(np.max(np.abs(xyz_lab(lab_xyz(prova, wp), wp) - prova)) < 1e-10, 'Erro na conversão direta e inversa')
    rel = {'it8': {'lote': 'R220702', 'media_de_lote': True, 'campos': campos, 'amostras': len(fonte),
                   'espectros_e_incertezas': False, 'condicao_declarada': 'D50, 2°, fundo branco',
                   'branco_xyz_pdf': (wp*100).round(6).tolist(), 'lab_iguais_ao_pdf': 288,
                   'max_abs_dC': numero(dif_c.max()), 'max_abs_dh_graus': numero(dif_h.max()),
                   'xyz_para_lab_dE76': resumo(np.linalg.norm(recon-fonte, axis=1)),
                   'xyz_para_lab_dE00': resumo(de00(fonte, recon))}}
    escuro = prova.copy()
    escuro[:, 0] = np.maximum(24., escuro[:, 0])
    claros = prova.copy()
    claros[:, 0] = np.minimum(90., claros[:, 0])
    srgb, cortes = via_srgb(prova, wp)
    cenarios = {
        'identidade': prova,
        'L_mais_3': prova + [3., 0., 0.],
        'b_mais_2': prova + [0., 0., 2.],
        'croma_menos_10_porcento': prova * [1., .9, .9],
        'piso_L_24': escuro,
        'teto_L_90': claros,
        'ida_volta_sRGB_8_bits': srgb,
    }
    rel['simulacoes_dE00'] = {nome: resumo(de00(prova, dst)) for nome, dst in cenarios.items()}
    rel['fora_do_sRGB_linear_entre_288'] = cortes
    rel['nota'] = 'Os cenários são hipotéticos. W e B são informados à parte. Sem limites de aceitação.'
    return rel


def medir(path, prova, destino):
    leitura = {}
    with path.open(encoding='utf-8-sig', newline='') as f:
        linhas = csv.reader(f)
        validar(next(linhas, []) == ['ID', 'L', 'a', 'b'], 'Exigidas as colunas ID,L,a,b')
        for r in linhas:
            validar(len(r) == 4 and r[0] in TODOS and r[0] not in leitura, 'ID desconhecido, repetido ou linha inválida')
            trio = tuple(map(float, r[1:]))
            validar(np.isfinite(trio).all() and 0 <= trio[0] <= 100, 'Lab inválido em ' + r[0])
            leitura[r[0]] = trio
    validar(set(leitura) == set(TODOS), 'Faltam leituras')
    amostra = np.array([leitura[k] for k in TODOS])
    with np.errstate(over='raise', invalid='raise'):
        d = de00(prova, amostra)
        d76 = np.linalg.norm(prova-amostra, axis=1)
    with destino.open('x', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['ID', 'dL', 'da', 'db', 'DeltaE76', 'DeltaE00'])
        for tag, delta, u, v in zip(TODOS, amostra-prova, d76, d):
            w.writerow([tag, *map(numero, delta), numero(u), numero(v)])
    return {'dE00': resumo(d), 'dE76': resumo(d76)}


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('it8', type=Path)
    cli.add_argument('pdf', type=Path)
    g = cli.add_mutually_exclusive_group()
    g.add_argument('--vetores', type=Path)
    g.add_argument('--baixar-vetores', action='store_true')
    cli.add_argument('--leituras', type=Path)
    cli.add_argument('--csv', type=Path, help='Destino novo para desvios das leituras')
    cli.add_argument('--json', type=Path)
    args = cli.parse_args()
    dados, prova, wp, campos = ler_entradas(args.it8, args.pdf)
    rel = ensaiar(dados, prova, wp, campos)
    if args.baixar_vetores:
        with urlopen(VETORES, timeout=30) as resposta:
            rel['validacao_dE00'] = referencia(resposta.read(100000).decode('ascii'))
    elif args.vetores:
        rel['validacao_dE00'] = referencia(args.vetores.read_text(encoding='ascii'))
    if bool(args.csv) != bool(args.leituras):
        cli.error('Forneça --leituras e --csv em conjunto.')
    if args.leituras:
        rel['leituras_fornecidas'] = medir(args.leituras, prova, args.csv)
    saida = json.dumps(rel, indent=2, ensure_ascii=False, allow_nan=False)
    if args.json:
        args.json.write_text(saida+'\n', encoding='utf-8')
    print(saida)
