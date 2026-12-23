"""Extrai uma cópia local do pacote verificado, sem executar o instalador. Requer unshield."""

from pathlib import Path
import py7zr, hashlib, subprocess, zipfile, argparse, shutil, tempfile, io, os


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("zip", type=Path)
    p.add_argument("destino", type=Path)
    a = p.parse_args()
    if a.destino.exists():
        raise SystemExit("Escolha uma pasta nova.")
    if not shutil.which("unshield"):
        raise SystemExit("O programa unshield precisa estar no PATH.")
    if (
        hashlib.sha256(a.zip.read_bytes()).hexdigest()
        != "eb3ef1fc347f46228fa716ca062c85eb257429f7df1e2c33ed48bc58a509ffc4"
    ):
        raise SystemExit("Esperava o ZIP oficial do WIDEsystem 5.7.4 build 97539.")
    with zipfile.ZipFile(a.zip) as z:
        dados = z.read("WIDEsystem-5.7.4-build-97539.exe")
    with tempfile.TemporaryDirectory() as tmp:
        with py7zr.SevenZipFile(io.BytesIO(dados[154242:]), mode="r") as ar:
            ar.extractall(tmp)
        subprocess.run(
            ["unshield", "-d", str(a.destino.resolve()), "x", str(Path(tmp) / "data1.cab")],
            check=True,
            stdout=subprocess.DEVNULL,
        )
    files = [f for f in a.destino.rglob("*") if f.is_file()]
    nomes = [f for f in files if f.suffix.lower() == ".it8"]
    print("DLL", next(f for f in files if f.name == "ScanTrustWorker.dll"))
    print("Tabelas IT8", len(nomes), "R220702.it8", any(f.name.lower() == "r220702.it8" for f in nomes))


if __name__ == "__main__":
    main()
