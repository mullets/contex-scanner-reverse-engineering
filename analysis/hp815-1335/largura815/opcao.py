from pathlib import Path
import os
ROOT=Path(__file__).resolve().parent
L=int(os.environ['FOLHA'])
assert L in (40,42)
PDF=ROOT/'kit'/('815-04-R25.pdf' if L==40 else '815-03-R24.pdf')
OUT=ROOT/f'r{L}'
OUT.mkdir(exist_ok=True)

