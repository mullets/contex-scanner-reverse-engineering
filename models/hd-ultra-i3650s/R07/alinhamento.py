"""Repetição do ensaio assimétrico de cinco câmeras sobre o PDF final R07."""

from pathlib import Path
import sys, json, argparse, hashlib

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root / "r06" / "alinhamento"))
import osa, bancada


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dll", type=Path)
    p.add_argument("saida", type=Path)
    args = p.parse_args()
    pdf = next((root / "folhas").glob("*Full*pdf"))

    def ler_folha(caminho):
        return caminho.read_bytes(), None, None

    bancada.ler_kit = osa.ler_kit = ler_folha
    bancada.lib = args.dll
    bancada.kit = pdf
    bancada.out = args.saida
    bancada.out.mkdir(exist_ok=True, parents=True)
    r = bancada.caso("assimetrico", [0.0, 1.0, -1.5, 2.0, 0.0], 0.5, True)
    r["sha256_pdf"] = hashlib.sha256(pdf.read_bytes()).hexdigest()
    (bancada.out / "alinhar.json").write_text(json.dumps(r, indent=2) + "\n")


if __name__ == "__main__":
    main()
