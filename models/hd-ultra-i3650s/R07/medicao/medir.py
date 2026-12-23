"""Compara Lab de uma impressão com R220702 e, separadamente, com W e B do marcador."""

import argparse, csv, hashlib, io, json, math, os, re, shlex, sys
from pathlib import Path
import numpy as np

BASE = Path(__file__).resolve().parent
R06 = BASE.parent / "r06"
os.environ["CAMP_R05"] = str(R06 / "r05")
sys.path.insert(0, str(R06 / "cor"))
from conferir_de00 import de00

REF = R06 / "r05" / "entradas" / "R220702.it8"
REF_SHA = "a00812548b8dacc2c76e07f77f16383dcc4398e84ea9640c8de602c35fca9163"
IT8 = [r + str(n) for r in "ABCDEFGHIJKL" for n in range(1, 23)] + [f"GS{i}" for i in range(24)]
SUB = [r + str(n) for r in "ABCDEFGHIJKL" for n in (1, 2, 3, 5, 6, 7, 9, 10, 11)]
IDS = IT8 + ["W", "B"]


def sha(b):
    return hashlib.sha256(b).hexdigest()


def tabela(raw):
    try:
        txt = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        txt = raw.decode("latin1")
    meta = {}
    if re.search(r"(?im)^\s*BEGIN_DATA_FORMAT\s*$", txt):
        estado = "cabecalho"
        cab = []
        linhas = []
        for linha in txt.splitlines():
            linha = linha.strip()
            if not linha or linha.startswith("#"):
                continue
            palavra = linha.split()[0].upper()
            if palavra == "BEGIN_DATA_FORMAT":
                if estado != "cabecalho":
                    raise ValueError("Use apenas uma tabela CGATS por vez.")
                estado = "formato"
            elif palavra == "END_DATA_FORMAT" and estado == "formato":
                estado = "antes"
            elif palavra == "BEGIN_DATA" and estado == "antes":
                estado = "dados"
            elif palavra == "END_DATA" and estado == "dados":
                estado = "fim"
            elif estado == "formato":
                cab.extend(shlex.split(linha, comments=True))
            elif estado == "dados":
                linhas.append(shlex.split(linha, comments=True))
            elif palavra in (
                "ILLUMINANT",
                "OBSERVER",
                "ILLUMINATION",
                "MEASUREMENT_CONDITION",
                "SAMPLE_BACKING",
                "NUMBER_OF_SETS",
                "NUMBER_OF_FIELDS",
            ):
                meta[palavra] = " ".join(shlex.split(linha, comments=True)[1:])
        if estado != "fim":
            raise ValueError("Seção CGATS incompleta.")
        for k, n in (("NUMBER_OF_SETS", len(linhas)), ("NUMBER_OF_FIELDS", len(cab))):
            if k in meta and int(meta[k]) != n:
                raise ValueError(f"{k} não coincide com os dados.")
        meta["formato"] = "CGATS"
    else:
        txt = txt.lstrip()
        if not txt:
            raise ValueError("Arquivo vazio.")
        cabecalho = txt.splitlines()[0]
        sep = max((";", ",", "\t"), key=cabecalho.count)
        reader = csv.reader(io.StringIO(txt), delimiter=sep, strict=True)
        cab = next(reader)
        linhas = list(reader)
        meta["formato"] = "CSV"
    cab = [k.strip().upper().replace("*", "").replace(" ", "_") for k in cab]
    if len(set(cab)) != len(cab):
        raise ValueError("Colunas repetidas.")
    ids = [
        cab.index(k)
        for k in ("CAMPO", "SAMPLE_ID", "SAMPLE_LOC", "SAMPLE_NAME", "ID", "SAMPLE_LABEL")
        if k in cab
    ]
    if not ids:
        raise ValueError("Falta a coluna de identificação dos campos.")

    def coluna(v):
        colunas = [cab.index(k) for k in ("LAB_" + v, "LAB" + v, v) if k in cab]
        if len(colunas) != 1:
            raise ValueError(f"Especifique uma coluna LAB_{v}.")
        return colunas[0]

    coords = [coluna(v) for v in "LAB"]
    medidos = {}
    pendentes = []
    vistos = set()
    for i, row in enumerate(linhas, 1):
        if not any(s.strip() for s in row):
            continue
        if len(row) != len(cab):
            raise ValueError(f"Registro {i} com quantidade de colunas incorreta.")
        nomes = set()
        for j in ids:
            chave = re.sub(r"^(GS|[A-L])0+(\d+)$", r"\1\2", row[j].strip().upper())
            if chave in IDS:
                nomes.add(chave)
        if len(nomes) != 1:
            raise ValueError(f"Identificação desconhecida ou ambígua no registro {i}.")
        nome = nomes.pop()
        if nome in vistos:
            raise ValueError(f"Campo repetido {nome}. Use uma leitura por campo.")
        vistos.add(nome)
        lab = [row[j].strip().replace(",", ".") for j in coords]
        if not all(lab):
            if any(lab):
                pendentes.append(nome)
            continue
        try:
            valores = tuple(float(v) for v in lab)
        except ValueError:
            raise ValueError(f"Valor Lab inválido em {nome}.") from None
        if (
            not all(math.isfinite(v) for v in valores)
            or not (0 <= valores[0] <= 100)
            or any(abs(v) > 250 for v in valores[1:])
        ):
            raise ValueError(f"Verifique a escala Lab em {nome}.")
        medidos[nome] = valores
    return medidos, pendentes, meta


def referencia():
    b = REF.read_bytes()
    if sha(b) != REF_SHA:
        raise ValueError("A referência do pacote difere da R220702 original.")
    ref, pendentes, meta = tabela(b)
    if list(ref) != IT8 or pendentes:
        raise ValueError("Referência incompleta.")
    wb = json.loads((R06 / "marcador.json").read_text(encoding="utf-8"))["WB"]
    if wb != [95.4375, -0.44921875, 2.296875, 23.98828125, -0.0390625, -0.828125]:
        raise ValueError("Dados W/B diferentes do marcador R06.")
    ref.update(W=tuple(wb[:3]), B=tuple(wb[3:]))
    return ref


def comparar(raw, confirmado=False):
    ref = referencia()
    med, parciais, meta = tabela(raw)
    for k in ("ILLUMINANT", "ILLUMINATION"):
        if k in meta:
            luz = meta[k].strip().upper().replace(" ", "")
            if re.search(r"D(?:55|60|65|75)|F(?:2|7|11)", luz) or luz in ("A", "C", "E"):
                raise ValueError("Iluminante diferente de D50 no arquivo.")
    if "OBSERVER" in meta and re.search(r"(?:10|1964)", meta["OBSERVER"]):
        raise ValueError("Observador diferente de 2° no arquivo.")
    linhas = []
    disponiveis = [k for k in IDS if k in med]
    if disponiveis:
        x = np.array([ref[k] for k in disponiveis], float)
        y = np.array([med[k] for k in disponiveis], float)
        erros = dict(zip(disponiveis, map(float, de00(x, y))))
    else:
        erros = {}
    e76 = {k: math.dist(ref[k], med[k]) for k in disponiveis}
    for k in IDS:
        tipo = "marcador" if k in ("W", "B") else "IT8"
        estado = "medido" if k in med else "incompleto" if k in parciais else "ausente"
        delta = [v - r for v, r in zip(med[k], ref[k])] if k in med else [None] * 3
        linhas.append(
            [
                k,
                tipo,
                estado,
                int(k in SUB),
                *ref[k],
                *med.get(k, [None] * 3),
                *delta,
                e76.get(k),
                erros.get(k),
            ]
        )
    carta = [k for k in IT8 if k in med]
    sub = [k for k in SUB if k in med]

    def resumo(ids):
        if not ids:
            return None
        return dict(
            n=len(ids),
            media_dE76=math.fsum(e76[k] for k in ids) / len(ids),
            media_dE00=math.fsum(erros[k] for k in ids) / len(ids),
            max_dE00=max(erros[k] for k in ids),
        )

    status = "288_completos" if len(carta) == 288 else "parcial" if carta else "sem_campos_IT8"
    info = dict(
        escopo="Comparação colorimétrica externa. Sem decisão do scanner.",
        referencia="R220702.it8",
        sha256_referencia=REF_SHA,
        sha256_entrada=sha(raw),
        d50_2_declarado=confirmado,
        metadados=meta,
        cobertura=status,
        n_it8=len(carta),
        n_subconjunto=len(sub),
        faltantes_it8=[k for k in IT8 if k not in med],
        triplas_incompletas=parciais,
        estatisticas_it8_disponiveis=resumo(carta),
        media_dE76_108=math.fsum(e76[k] for k in SUB) / 108 if len(sub) == 108 else None,
        maiores_erros_dE00=[
            dict(campo=k, dE00=erros[k], dE76=e76[k], no_grupo_108=k in SUB)
            for k in sorted(carta, key=erros.get, reverse=True)[:10]
        ],
        marcador={k: dict(dE00=erros[k], dE76=e76[k]) if k in med else None for k in ["W", "B"]},
        aviso_referencia=(
            "Todos os campos informados repetem a referência. Confira a origem dos dados."
            if carta and all(e76[k] == 0 for k in carta)
            else None
        ),
    )
    return info, linhas


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("arquivo", type=Path)
    p.add_argument("saida", type=Path)
    p.add_argument(
        "--d50-2",
        action="store_true",
        help="Registra sua confirmação de iluminante D50 e observador 2°.",
    )
    a = p.parse_args()
    try:
        info, linhas = comparar(a.arquivo.read_bytes(), a.d50_2)
        a.saida.mkdir(parents=True, exist_ok=False)
    except (OSError, ValueError, csv.Error) as e:
        p.error(str(e))
    (a.saida / "resumo.json").write_text(
        json.dumps(info, ensure_ascii=False, allow_nan=False, indent=2) + "\n", encoding="utf-8"
    )
    with (a.saida / "comparacao.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(
            [
                "campo",
                "tipo",
                "estado",
                "no_grupo_108",
                "ref_L",
                "ref_a",
                "ref_b",
                "med_L",
                "med_a",
                "med_b",
                "dif_L",
                "dif_a",
                "dif_b",
                "dE76",
                "dE00",
            ]
        )
        w.writerows(
            [[str(x).replace(".", ",") if isinstance(x, float) else x for x in row] for row in linhas]
        )
    print(f"IT8 {info['n_it8']}/288, grupo {info['n_subconjunto']}/108.")
    if not a.d50_2:
        print(
            "Condição D50/2° sem confirmação. Verifique a configuração antes de interpretar as diferenças."
        )
    if info["aviso_referencia"]:
        print(info["aviso_referencia"])
    if info["media_dE76_108"] is not None:
        print(f"ΔE76 médio do grupo de 108 = {info['media_dE76_108']:.4f}")
    for k, d in info["marcador"].items():
        if d:
            print(f"Marcador {k}, ΔE00 {d['dE00']:.4f}")
    for r in info["maiores_erros_dE00"][:3]:
        print(f"{r['campo']}  ΔE00 {r['dE00']:.4f}")
    print(info["escopo"])


if __name__ == "__main__":
    main()
