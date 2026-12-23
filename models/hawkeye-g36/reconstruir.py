#!/usr/bin/env python3
"""Reconstrói os arquivos originais sem executá-los; valida cada parte e o total."""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile

here = Path(__file__).resolve().parent
root = here.parents[1]
manifest = json.loads((here / "manifesto-partes.json").read_text(encoding="utf-8"))

def reconstruct(entry, output):
    target = output / Path(entry["original_name"]).name
    if target.exists():
        raise FileExistsError(f"Não sobrescrevo: {target}")
    total = hashlib.sha256()
    count = 0
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=output, prefix=".reconstruir-", delete=False) as out:
            temporary = Path(out.name)
            for part in entry["parts"]:
                source = root / entry["parts_dir"] / part["name"]
                data = source.read_bytes()
                if len(data) != part["size"] or hashlib.sha256(data).hexdigest() != part["sha256"]:
                    raise ValueError(f"Parte inválida: {source}")
                out.write(data)
                total.update(data)
                count += len(data)
        if count != entry["original_size"] or total.hexdigest() != entry["original_sha256"]:
            raise ValueError(f"Original inválido: {target}")
        # Link atômico, sem sobrescrever arquivo preexistente.
        target.hardlink_to(temporary)
        print(f"OK {target.name}: {count} bytes; SHA-256 {total.hexdigest()}")
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--todos", action="store_true")
    group.add_argument("--arquivo", choices=[e["original_name"] for e in manifest])
    parser.add_argument("--saida", type=Path, default=Path("reconstruidos"))
    args = parser.parse_args()
    args.saida.mkdir(parents=True, exist_ok=True)
    for entry in manifest:
        if args.todos or entry["original_name"] == args.arquivo:
            reconstruct(entry, args.saida)

if __name__ == "__main__":
    main()
