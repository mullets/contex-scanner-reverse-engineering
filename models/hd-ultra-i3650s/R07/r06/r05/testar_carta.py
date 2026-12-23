"""Reconhecimento da imagem IT8 e comparação dos pontos de leitura, sem gravar calibração."""

from carta import *
import argparse, json, csv, zipfile, io
from pathlib import Path
from bateria import exigir


def linear(a):
    v = np.arange(256) / 255.0
    lut = np.rint(255 * np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)).astype("u1")
    return lut[a]


def extrair(g):
    return np.concatenate((g[1:13, 1:23, :].reshape((-1, g.shape[-1])), g[14, :, :]), axis=0)


def main(worker, kit, out, cinza):
    out.mkdir(exist_ok=True, parents=True)
    b, _, _ = ler_kit(kit)
    p = fitz.open(stream=b, filetype="pdf")
    with zipfile.ZipFile(kit) as z:
        r = list(csv.reader(io.StringIO(z.read("HD_Ultra_R04/dados/posicoes.csv").decode())))[1:]
    xy = np.asarray([line[1:3] for line in r], float)
    mwh = np.asarray([line[3:5] for line in r], float)
    l = Carta(worker)
    casos = []
    pontos = []

    def testar(im, dpi, nome, modo, altura=7):
        pc = [0x101296B0, 0x1012D3E0][modo]
        info = l.carta(im, dpi, metodo=pc)
        ok = info["retorno"] == [1, 0][modo]
        registro = dict(fonte=nome, ppi=dpi, metodo=hex(pc), altura_pol=altura, sucesso=ok, **info)
        if ok:
            pts = extrair(l.centros)
            cores = extrair(l.campos)
            registro["centros_preenchidos"] = int(np.sum(np.all(pts > 0, axis=1)))
            if nome.startswith("R04"):
                origem = np.floor(np.asarray([19.1, 50.8]) * dpi / 25.4)
                coords = (pts.astype(float) + origem + 0.5) * 25.4 / dpi
                dv = coords - xy
                dist = np.linalg.norm(dv, axis=1)
                dentro = np.all(np.abs(dv) < mwh * 0.5, axis=1)
                registro.update(
                    centros_dentro_do_campo=int(dentro.sum()),
                    desvio_max_mm=round(float(dist.max()), 4),
                    max_x_mm=round(float(np.abs(dv[:, 0]).max()), 4),
                    max_y_mm=round(float(np.abs(dv[:, 1]).max()), 4),
                )
                for i, (pt, valor) in enumerate(zip(coords, cores)):
                    pontos.append(
                        [
                            nome,
                            dpi,
                            hex(pc),
                            altura,
                            r[i][0],
                            *xy[i],
                            *pt.round(4),
                            int(dentro[i]),
                            *valor.round(3),
                        ]
                    )
        print(
            nome,
            dpi,
            hex(pc),
            altura,
            ok,
            registro.get("centros_dentro_do_campo"),
            registro.get("desvio_max_mm"),
            info["retorno"],
            info["log"][-1:],
            flush=True,
        )
        casos.append(registro)

    for dpi in [200, 300, 400, 600, 1200]:
        a = rgb(p, dpi)
        for modo in (0, 1):
            testar(a, dpi, "R04_RGB", modo)
            testar(linear(a), dpi, "R04_linear", modo)
        del a
    if cinza:
        raw = np.memmap(cinza, dtype="u1", mode="r", shape=(13992, 26322))
        # Referência do arquivo bruto na janela de 8 x 7 polegadas, deslocada para a origem da largura útil.
        for dpi in [200, 600]:
            ref = np.asarray(
                Image.fromarray(raw[1200:5400, 561:5361])
                .resize((8 * dpi, 7 * dpi), Image.Resampling.BOX)
                .convert("RGB")
            )
            for modo in (0, 1):
                testar(ref, dpi, "original_cinza", modo)
                testar(linear(ref), dpi, "original_cinza_linear", modo)
    for modo in (0, 1):
        testar(np.full((1400, 1600, 3), 255, "u1"), 200, "branco", modo)
        testar(linear(rgb(p, 200, x=(1105 - 914.4) / 2)), 200, "recorte_36", modo)
    for h in (5.5, 5.75, 6, 6.5, 7.5, 8, 9):
        testar(rgb(p, 200, h=h * 25.4), 200, "janela_exploratoria", 1, h)
    a = linear(rgb(p, 400))
    for piso in (0, 3, 5, 7, 8, 9, 10, 11, 12, 15, 20):
        testar(np.maximum(a, piso), 400, "preto_minimo_" + str(piso), 0)
    (out / "carta.json").write_text(
        json.dumps(casos, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
    with (out / "centros.csv").open("w", newline="", encoding="utf8") as f:
        w = csv.writer(f)
        w.writerow(
            "fonte ppi rotina h_pol campo x_prev_mm y_prev_mm x_lido_mm y_lido_mm dentro R G B".split()
        )
        w.writerows(pontos)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("worker", "kit", "out"):
        p.add_argument(key, type=Path)
    p.add_argument("--cinza", type=Path)
    a = p.parse_args()
    main(a.worker, a.kit, a.out, a.cinza)
