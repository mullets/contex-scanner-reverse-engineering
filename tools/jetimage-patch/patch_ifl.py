#!/usr/bin/env python3
"""Corrige dois travamentos do ifl.dll 1.0.0.5 (JETimage 6.2.10) quando o valor
"DeviceMode" da impressora nao existe. Uso: patch_ifl.py ifl.dll saida.dll
O ifl.dll e da Contex/HP e nao vai para o repositorio."""
import hashlib, sys

ORIG_MD5 = "1de856c7cd584f38cb7e28b94b73f44d"
PATCHES = [
    # 1) decodificador hex 0x100715f0: testa o ponteiro (nao o tamanho) antes do strlen
    (0x709F8, "837d0c00578b7d087447", "578b7d0885ff74499090"),
    # 2) Right()/copia 0x1001ad10: jecxz pula a copia quando o texto de origem e NULL
    (0x1A1A1, "8b0e8bd08a018802414284c075f6", "8b0ee30a8a1188104140 84d275f6".replace(" ", "")),
]

src, dst = sys.argv[1], sys.argv[2]
d = bytearray(open(src, "rb").read())
if hashlib.md5(d).hexdigest() != ORIG_MD5:
    sys.exit("ifl.dll diferente do esperado (MD5); nada foi alterado")
for off, old, new in PATCHES:
    old, new = bytes.fromhex(old), bytes.fromhex(new)
    assert d[off:off + len(old)] == old, hex(off)
    d[off:off + len(new)] = new
open(dst, "wb").write(d)
print("ok", hashlib.md5(d).hexdigest())
