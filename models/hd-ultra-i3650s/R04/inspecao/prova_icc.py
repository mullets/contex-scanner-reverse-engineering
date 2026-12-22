"""Predição ICC do alvo em Lab da CAMP. Requer Little CMS 2 no sistema.

Leia ICC.md antes de aplicar a uma impressora. O programa não abre filas de
impressão e não acessa o scanner. Aceita um ou mais perfis RGB/CMYK de saída.
"""
import argparse
import csv
import ctypes as ct
from ctypes.util import find_library
from contextlib import contextmanager
from hashlib import sha256
import json
from pathlib import Path
import sys
import numpy as np

RAIZ = Path(__file__).resolve().parents[1]
sys.path.append(str(RAIZ/'validacao'))
from cor00 import TODOS, ler_entradas, de00

# Códigos Little CMS 2 em include/lcms2.h. BPC somente no comparativo relativo.
MODOS = [('perceptual', 0, False), ('relativo', 1, False),
         ('relativo_bpc', 1, True), ('saturacao', 2, False), ('absoluto', 3, False)]
NOOPTIMIZE, BLACKPOINTCOMPENSATION = 0x0100, 0x2000
U, P = ct.c_uint32, ct.c_void_p


def exigir(ok, msg):
    if not ok:
        raise ValueError(msg)


def carregar():
    nome = find_library('lcms2')
    exigir(nome, 'Biblioteca compartilhada lcms2 não encontrada')
    lib = ct.CDLL(nome)
    for funcao, resultado, args in [
        ('cmsGetEncodedCMMversion', ct.c_int, []),
        ('cmsCreateLab4Profile', P, [P]), ('cmsCreate_sRGBProfile', P, []),
        ('cmsOpenProfileFromMem', P, [P, U]), ('cmsCloseProfile', ct.c_int, [P]),
        ('cmsGetColorSpace', U, [P]), ('cmsGetDeviceClass', U, [P]),
        ('cmsFormatterForColorspaceOfProfile', U, [P, U, ct.c_int]),
        ('cmsCreateTransform', P, [P, U, P, U, U, U]), ('cmsDeleteTransform', None, [P]),
        ('cmsDoTransform', None, [P, P, P, U])]:
        f = getattr(lib, funcao)
        f.restype, f.argtypes = resultado, args
    return lib


@contextmanager
def perfil(lib, raw):
    if raw is None:
        handle = lib.cmsCreateLab4Profile(None)
    elif raw == 'sRGB':
        handle = lib.cmsCreate_sRGBProfile()
    else:
        exigir(128 <= len(raw) <= 2**32-1 and raw[36:40] == b'acsp', 'Cabeçalho ICC inválido')
        handle = lib.cmsOpenProfileFromMem(raw, len(raw))
    exigir(handle, 'Falha ao abrir perfil ICC')
    try:
        yield handle
    finally:
        lib.cmsCloseProfile(handle)


def estrutura(lib, handle):
    sig = lib.cmsGetColorSpace(handle).to_bytes(4, 'big').decode('ascii').strip()
    classe = lib.cmsGetDeviceClass(handle).to_bytes(4, 'big').decode('ascii')
    return sig, classe


def converter(lib, origem, destino, pontos, tipo, intento, bpc=False):
    """Transformação sem LUT de otimização. Os buffers Lab usam float64."""
    formato = lib.cmsFormatterForColorspaceOfProfile

    def chave(h, dtype):
        formato_lab = np.dtype(dtype) == np.dtype(np.float64)
        exige = estrutura(lib, h)[0]
        canais = {'RGB': 3, 'CMYK': 4, 'Lab': 3}
        exigir(exige in canais and (exige == 'Lab') == formato_lab, 'Tipos de perfil incompatíveis')
        n = 0 if formato_lab else np.dtype(dtype).itemsize
        cod = formato(h, n, int(formato_lab))
        exigir(cod and ((cod >> 3) & 15) == canais[exige], 'Formato CMS inesperado')
        return cod, canais[exige]

    origem_fmt, nin = chave(origem, pontos.dtype)
    destino_fmt, nout = chave(destino, tipo)
    dados = np.ascontiguousarray(pontos)
    exigir(dados.ndim == 2 and dados.shape[1] == nin and len(dados) < 2**32, 'Entrada incompatível')
    saida = np.empty((len(dados), nout), tipo)
    flags = NOOPTIMIZE | (BLACKPOINTCOMPENSATION if bpc else 0)
    etapa = lib.cmsCreateTransform(origem, origem_fmt, destino, destino_fmt, intento, flags)
    exigir(etapa, 'Não foi possível transformar o perfil nos dois sentidos')
    try:
        lib.cmsDoTransform(etapa, dados.ctypes.data, saida.ctypes.data, len(dados))
    finally:
        lib.cmsDeleteTransform(etapa)
    exigir(np.isfinite(saida).all(), 'Código inválido na saída da transformação')
    return saida


def controle(lib, lab, alvos):
    ident = converter(lib, lab, lab, alvos, np.float64, 1)
    erro = float(np.max(np.abs(ident-alvos)))
    exigir(erro < .0001, 'Controle Lab → Lab falhou')
    with perfil(lib, 'sRGB') as rgb:
        notas = {}
        for tipo in (np.uint8, np.uint16):
            n = np.iinfo(tipo).max
            amostra = np.array([[0]*3, [n]*3, [n, 0, 0]], dtype=tipo)
            leitura = converter(lib, rgb, lab, amostra, np.float64, 3)
            teorico = np.array([[0, 0, 0], [100, 0, 0], [54.29, 80.81, 69.89]])
            erro_rgb = float(np.max(np.abs(leitura-teorico)))
            exigir(erro_rgb < .05, 'Controle sRGB D50 falhou')
            volta = converter(lib, lab, rgb, leitura, tipo, 3)
            perda = int(np.max(abs(volta.astype(int)-amostra)))
            exigir(perda <= 1, 'Falha na quantização dos primários')
            notas[str(np.dtype(tipo))] = dict(erro_max_lab=round(erro_rgb, 7), erro_max_codigo=perda)
    return dict(max_abs_lab_identidade=round(erro, 9), pontos_controle_srgb=notas)


def simular(lib, lab, alvos, perfis):
    ensaios, erros, descritores, brancos = [], {}, [], []
    for idx, path in enumerate(perfis, 1):
        rotulo = f'P{idx:02d}'
        raw = path.read_bytes()
        with perfil(lib, raw) as dev:
            canais, classe = estrutura(lib, dev)
            exigir(canais in ('RGB', 'CMYK') and classe in ('prtr', 'mntr', 'scnr', 'spac'),
                   'É necessário um perfil RGB ou CMYK bidirecional')
            descritores.append(dict(codigo=rotulo, arquivo=path.name, espaco=canais, classe=classe,
                                    sha256=sha256(raw).hexdigest()))
            branco = np.array([[0]*4 if canais == 'CMYK' else [65535]*3], np.uint16)
            medida = converter(lib, dev, lab, branco, np.float64, 3)[0]
            brancos.append(dict(perfil=rotulo, branco_nominal_lab=medida.round(4).tolist()))
            for modo, intento, bpc in MODOS:
                for bits, tipo in [(8, np.uint8), (16, np.uint16)]:
                    nome = f'{rotulo}_{modo}_{bits}'
                    dispositivo = converter(lib, lab, dev, alvos, tipo, intento, bpc)
                    # Sempre colorimétrico absoluto na volta. Não desfaz a compressão de gama da ida.
                    retorno = converter(lib, dev, lab, dispositivo, np.float64, 3)
                    delta = de00(alvos, retorno)
                    exigir(np.isfinite(delta).all(), 'ΔE00 inválido')
                    erros[nome] = delta
                    carta = delta[:288]
                    gs = retorno[264:288]
                    ensaios.append(dict(ensaio=nome, perfil=rotulo, intencao=modo, bits=bits,
                        media=round(float(carta.mean()), 6), mediana=round(float(np.median(carta)), 6),
                        p95=round(float(np.percentile(carta, 95)), 6), maximo=round(float(carta.max()), 6),
                        pior_id=TODOS[carta.argmax()], W=round(float(delta[288]), 6), B=round(float(delta[289]), 6),
                        L_W=round(float(retorno[288, 0]), 4), L_B=round(float(retorno[289, 0]), 4),
                        L_GS23=round(float(gs[-1, 0]), 4),
                        GS_nao_decrescentes=int((np.diff(gs[:, 0]) >= 0).sum()),
                        GS_min_dE00=round(float(de00(gs[1:], gs[:-1]).min()), 6)))
    return ensaios, erros, descritores, brancos


def executar(it8, pdf, iccs, pasta):
    lib = carregar()
    _, alvos, _, _ = ler_entradas(it8, pdf)
    with perfil(lib, None) as lab:
        testes = controle(lib, lab, alvos)
        linhas, desvios, perfis, brancos = simular(lib, lab, alvos, iccs)
    relatorio = dict(lcms=lib.cmsGetEncodedCMMversion(), cenarios=len(linhas),
                     campos_por_cenario=len(alvos), perfis=perfis, controles=testes,
                     branco_previsto_por_perfil=brancos,
                     retorno='colorimétrico absoluto, sem compensação do ponto preto',
                     escopo='Predições de perfil sem medição de impresso ou tolerância do fabricante')
    pasta.mkdir(parents=True, exist_ok=True)
    arquivos = [pasta/f'icc_{nome}' for nome in ['resumo.csv', 'campos.csv', 'perfis.json']]
    exigir(not any(p.exists() for p in arquivos), 'Escolha um destino sem resultados anteriores')
    with arquivos[0].open('x', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, list(linhas[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(linhas)
    with arquivos[1].open('x', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['ID', *desvios.keys()])
        for tag, row in zip(TODOS, np.column_stack(list(desvios.values())), strict=True):
            writer.writerow([tag, *(f'{v:.5f}' for v in row)])
    with arquivos[2].open('x', encoding='utf-8') as f:
        json.dump(relatorio, f, indent=2, ensure_ascii=False, allow_nan=False)
        f.write('\n')
    print(f'{len(perfis)} perfis, {len(linhas)} cenários, {len(linhas) * len(alvos)} comparações.')
    for perfil_info in perfis:
        codigo = perfil_info['codigo']
        pior = min((x for x in linhas if x['perfil'] == codigo), key=lambda x: (x['maximo'], x['media']))
        print(codigo, perfil_info['arquivo'], 'menor máximo da carta', pior['maximo'], pior['ensaio'])


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('it8', type=Path)
    cli.add_argument('pdf', type=Path)
    cli.add_argument('perfis', nargs='+', type=Path)
    cli.add_argument('--destino', type=Path, required=True)
    args = cli.parse_args()
    executar(args.it8, args.pdf, args.perfis, args.destino)
