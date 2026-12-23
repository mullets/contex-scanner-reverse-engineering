"""Repete o leitor x86, o ensaio de transporte e a localização de campos com a arte final."""

import argparse, hashlib, sys, json, subprocess, tempfile
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("dll", type=Path)
p.add_argument("saida", type=Path)
p.add_argument("--modelo", type=Path, default=Path(__file__).resolve().parents[3])
p.add_argument(
    "--cinza", type=Path, help="Referência privada opcional de 600 ppi. Não é digitalização da R08."
)
p.add_argument("--grupo", choices=["leitor", "carta", "aux", "transporte", "todos"], default="todos")
a = p.parse_args()
mod = a.modelo.resolve()
origem = mod / "R08" / "CAMP_HD_Ultra_Full_Calibration_R08.pdf"
r05 = mod / "R07" / "r06" / "r05"
r04 = mod / "R04"
dll = a.dll.resolve()
saida = a.saida.resolve()
saida.mkdir(exist_ok=True, parents=True)
kit = next((r05 / "entradas").glob("*R04B.zip"))
sys.path[:0] = [str(r05), str(r04 / "fonte")]
import bateria, plotter, transporte, autoteste, testar_carta, conferir_campos


def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


assert sha(origem) == "2af4aca94c16b14668b2563de621c2ff0f09f37929595e337fe05879216cf966"
if a.cinza:
    assert sha(a.cinza) == "75a83cc0fad9a0c10d52a71ae6c546cfc185f593a55ff58440bb01c4565951af"
_, _, ref = bateria.ler_kit(kit)
with tempfile.TemporaryDirectory() as tmp:
    giro = Path(tmp) / "giro.pdf"
    plotter.produzir(origem, giro)

    def arte(z):
        assert z.resolve() == kit.resolve()
        return origem.read_bytes(), giro.read_bytes(), ref

    for m in (bateria, transporte, autoteste, testar_carta, conferir_campos):
        m.ler_kit = arte
    if a.grupo in ("leitor", "todos"):
        bateria.main(dll, kit, saida, a.cinza)
    if a.grupo in ("transporte", "todos"):
        transporte.main(dll, kit, saida)
    if a.grupo in ("carta", "todos"):
        testar_carta.main(dll, kit, saida, a.cinza)
        conferir_campos.main(kit, saida)
    if a.grupo in ("aux", "todos"):
        autoteste.main(dll, saida)
        with (saida / "referencia_it8.json").open("w") as f:
            subprocess.run(
                [
                    sys.executable,
                    "-B",
                    r05 / "it8_ref" / "verificar.py",
                    dll,
                    r05 / "entradas" / "R220702.it8",
                ],
                stdout=f,
                check=True,
            )
        subprocess.run(
            [sys.executable, "-B", r05.parent / "perfil" / "empty.py", dll, "--saida", saida], check=True
        )
