"""Conferência independente do erro de ajuste de perfil nos 288 campos, em ponto flutuante."""

import csv, argparse
import numpy as np
from pathlib import Path
from cor import BASE, Cor, entradas


def de00(x, y):
    L, a, b = x.T
    K, c, d = y.T
    z = ((np.hypot(a, b) + np.hypot(c, d)) / 2) ** 7
    g = 1 + 0.5 * (1 - np.sqrt(z / (z + 25**7)))
    aa, cc = a * g, c * g
    C, D = np.hypot(aa, b), np.hypot(cc, d)
    H = np.degrees(np.arctan2(b, aa)) % 360
    I = np.degrees(np.arctan2(d, cc)) % 360
    h = I - H
    h = np.where(C * D == 0, 0, np.where(abs(h) <= 180, h, h - 360 * np.sign(h)))
    dh = 2 * np.sqrt(C * D) * np.sin(np.radians(h / 2))
    A = (L + K) / 2
    B = (C + D) / 2
    P = np.where(C * D == 0, H + I, np.where(abs(I - H) <= 180, (H + I) / 2, ((H + I) / 2 + 180) % 360))
    cos = lambda x: np.cos(np.radians(x))
    T = 1 - 0.17 * cos(P - 30) + 0.24 * cos(2 * P) + 0.32 * cos(3 * P + 6) - 0.20 * cos(4 * P - 63)
    l = (K - L) / (1 + 0.015 * (A - 50) ** 2 / np.sqrt(20 + (A - 50) ** 2))
    c = (D - C) / (1 + 0.045 * B)
    h = dh / (1 + 0.015 * B * T)
    rt = -2 * np.sqrt(B**7 / (B**7 + 25**7)) * np.sin(np.radians(60 * np.exp(-(((P - 275) / 25) ** 2))))
    return np.sqrt(l * l + c * c + h * h + rt * c * h)


def main(worker, campos):
    img, tab, _ = entradas(worker)
    with campos.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    rgb = np.array([[float(row["corrigido_x86_" + i]) for i in "RGB"] for row in rows])
    erros = np.array([float(row["erro_interno_x86"]) for row in rows])
    leitor = Cor(img, tab)
    leitor.calcular(rgb)
    assert len(rows) == len(leitor.campos) == 288
    assert [row["campo"] for row in rows] == [z[0] for z in leitor.campos]
    referencia = np.array([z[2] for z in leitor.campos])
    leitura = np.array([z[4] for z in leitor.campos])
    medidos = de00(referencia, leitura)
    maximo = abs(medidos - erros).max()
    print(
        f"288 campos, média ΔE00 {medidos.mean():.10f}, média x86 {erros.mean():.10f}, maior diferença absoluta {maximo:.10f}"
    )
    assert maximo < 1e-5


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dll", type=Path)
    p.add_argument("--campos", type=Path, default=BASE.parent / "perfil" / "campos_600.csv")
    args = p.parse_args()
    main(args.dll, args.campos)
