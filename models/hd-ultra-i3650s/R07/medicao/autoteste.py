"""Controles numéricos em memória, sem leituras de uma impressão."""

import numpy as np
from medir import BASE, REF, IT8, SUB, IDS, tabela, referencia, comparar, de00


def falhar(raw):
    try:
        comparar(raw)
    except ValueError:
        return
    raise AssertionError("Dado inválido passou pelo leitor.")


def main():
    if not __debug__:
        raise RuntimeError("Execute sem -O para habilitar as verificações.")
    x = np.array([[50, 2.6772, -79.7751], [50, 3.1571, -77.2803], [50, 2.8361, -74.0200]], float)
    y = np.array([[50, 0, -82.7485]] * 3, float)
    assert np.allclose(de00(x, y), [2.0425, 2.8615, 3.4412], atol=0.00005, rtol=0)
    ref = referencia()
    assert len(IT8) == 288 and len(SUB) == 108 and len(ref) == 290
    branco = (BASE / "modelo.csv").read_bytes()
    vazio, linhas = comparar(branco)
    assert [r[0] for r in linhas] == IDS
    assert vazio["n_it8"] == 0 and vazio["media_dE76_108"] is None and not vazio["triplas_incompletas"]
    controle, _ = comparar(REF.read_bytes(), True)
    assert controle["n_it8"] == 288 and controle["media_dE76_108"] == 0
    assert controle["estatisticas_it8_disponiveis"]["max_dE00"] == 0 and controle["aviso_referencia"]
    linhas = ["SAMPLE_ID,LAB_L,LAB_A,LAB_B"]
    for k in SUB:
        l, a, b = ref[k]
        if k == "A1":
            l += 3
            a += 4
        linhas.append(f"{k},{l},{a},{b}")
    linhas.extend(["L13,15,,2", "W,95.4375,-0.44921875,2.296875", "B,24.98828125,-0.0390625,-0.828125"])
    parcial, _ = comparar(("\n".join(linhas)).encode())
    assert parcial["cobertura"] == "parcial" and parcial["triplas_incompletas"] == ["L13"]
    assert parcial["n_it8"] == 108 and parcial["n_subconjunto"] == 108
    assert abs(parcial["media_dE76_108"] - 5 / 108) < 1e-12
    assert parcial["maiores_erros_dE00"][0]["campo"] == "A1"
    assert parcial["marcador"]["W"]["dE00"] == 0 and parcial["marcador"]["B"]["dE76"] == 1
    exemplo = b"campo;L*;a*;b*\na01;20,58;12,00;6,57\n"
    dado, _ = comparar(exemplo)
    assert dado["n_it8"] == 1 and dado["media_dE76_108"] is None
    assert dado["estatisticas_it8_disponiveis"]["max_dE00"] == 0
    cgats = b'CGATS.17\nILLUMINANT "D50"\nOBSERVER "2"\nBEGIN_DATA_FORMAT\nSAMPLE_ID SAMPLE_LOC LAB_L LAB_A LAB_B\nEND_DATA_FORMAT\nBEGIN_DATA\n1 "A01" 20.58 12.00 6.57\nEND_DATA\n'
    assert tabela(cgats)[0] == tabela(exemplo)[0]
    falhar(cgats.replace(b"D50", b"D65"))
    falhar(cgats.replace(b'OBSERVER "2"', b'OBSERVER "10"'))
    falhar(exemplo + b"A1;21;12;2\n")
    falhar(exemplo + b"Z9;21;12;2\n")
    falhar(exemplo + b"A2;nan;3;4\n")
    print("Autoteste numérico e de importação concluído em memória. Nenhuma impressão foi medida.")


if __name__ == "__main__":
    main()
