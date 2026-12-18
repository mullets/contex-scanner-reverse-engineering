#!/usr/bin/env python3
"""Corrige o travamento do JETimage (ifl.dll 1.0.0.5, offset 0x71608) quando o formato
de impressão não tem o valor "DeviceMode".

A rotina 0x100715f0 converte 2 caracteres hexadecimais num byte. Ela só testa o
tamanho (2º argumento) e faz strlen() no ponteiro, que vem NULL quando "DeviceMode"
não existe (o tamanho fica com lixo da pilha). O patch troca o teste do tamanho por
um teste do ponteiro: ponteiro NULL -> devolve 0, sem ler a memória.

Uso: python3 patch_ifl.py ifl.dll ifl-corrigido.dll
O arquivo da HP não vai para o repositório; só este script.
"""
import sys, hashlib
src, dst = sys.argv[1], sys.argv[2]
b = bytearray(open(src, "rb").read())
OFF = 0x709F8  # arquivo; VA 0x100715f8 (seção .text: VA-RVA = arquivo, ver abaixo)
old = bytes.fromhex("837d0c00578b7d087447")   # cmp [ebp+0c],0 / push edi / mov edi,[ebp+8] / je +47
new = bytes.fromhex("578b7d0885ff74499090")   # push edi / mov edi,[ebp+8] / test edi,edi / je 0x10071649 / nop nop
if b[OFF:OFF+10] != old:
    sys.exit("bytes esperados não encontrados: versão diferente de ifl.dll? nada foi alterado")
b[OFF:OFF+10] = new
open(dst, "wb").write(b)
print("ok", hashlib.md5(b).hexdigest())
