#!/usr/bin/env python3
"""Aplica (ou desfaz) a modificacao "SidSpeed para todos os nos" no ohci1394.sys do Windows XP.

Nao contem nenhum arquivo da Microsoft: so altera o arquivo que ja esta no disco do XP,
e so se o MD5 bater com uma versao conhecida.

Uso (no Linux, com a particao do XP montada para escrita e o XP DESLIGADO):
  sudo python3 patch_ohci1394.py /mnt/xp            # aplica
  sudo python3 patch_ohci1394.py /mnt/xp --desfazer # volta o original do backup
  python3 patch_ohci1394.py /mnt/xp --conferir      # so mostra a versao, nao grava
"""
import hashlib, os, shutil, sys

# md5 original -> (versao, [(deslocamento, bytes originais, bytes novos)], md5 final)
VERSOES = {
    "2553f7c60b8d291b5a812245e6d4da6e": (
        "5.1.2600.5706 (xpsp_sp3_qfe.081105-1301)",
        [(0x128, b"\x33\x01", b"\xb5\x1c"), (0x3AD, b"\x75\x0e", b"\x90\x90")],
        "8868b181aaaf2a78231856677888d52d"),
    "ca33832df41afb202ee7aeb05145922f": (
        "5.1.2600.5512 (xpsp.080413-2108)",
        [(0x128, b"\xb2\x51", b"\x34\x6d"), (0x3AD, b"\x75\x0e", b"\x90\x90")],
        "0349189f74f862e0c392524bbf42f26f"),
}
FINAIS = {v[2]: k for k, v in VERSOES.items()}


def md5(caminho):
    with open(caminho, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def achar(raiz, *partes):
    """Acha o caminho sem depender de maiusculas/minusculas (NTFS montado no Linux)."""
    atual = raiz
    for p in partes:
        nomes = {n.lower(): n for n in os.listdir(atual)}
        if p.lower() not in nomes:
            sys.exit(f"Nao achei {p} em {atual}")
        atual = os.path.join(atual, nomes[p.lower()])
    return atual


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    raiz = sys.argv[1]
    modo = sys.argv[2] if len(sys.argv) > 2 else ""
    alvo = achar(raiz, "WINDOWS", "system32", "drivers", "ohci1394.sys")
    bk1 = os.path.join(raiz, "backup-ohci1")
    bk2 = os.path.join(raiz, "backup-ohci2")
    atual = md5(alvo)
    print(f"Arquivo: {alvo}\nMD5 atual: {atual}")

    if modo == "--conferir":
        if atual in VERSOES:
            print(f"Original conhecido: {VERSOES[atual][0]}. Pode aplicar.")
        elif atual in FINAIS:
            print(f"Ja modificado (original {VERSOES[FINAIS[atual]][0]}).")
        else:
            print("Versao desconhecida: NAO aplicar. Mande o arquivo para analise.")
        return

    if modo == "--desfazer":
        for bk in (bk1, bk2):
            c = os.path.join(bk, "ohci1394.sys")
            if os.path.exists(c) and md5(c) in VERSOES:
                shutil.copy2(c, alvo)
                os.sync()
                print(f"Original restaurado de {c}. MD5: {md5(alvo)}")
                return
        sys.exit("Nenhum backup valido encontrado em backup-ohci1/backup-ohci2.")

    if atual in FINAIS:
        sys.exit("O arquivo ja esta modificado. Nada a fazer.")
    if atual not in VERSOES:
        sys.exit("Versao desconhecida: NAO vou alterar. Use --conferir e mande o arquivo para analise.")
    versao, trocas, final = VERSOES[atual]
    print(f"Versao: {versao}")

    for bk in (bk1, bk2):
        os.makedirs(bk, exist_ok=True)
        c = os.path.join(bk, "ohci1394.sys")
        if os.path.exists(c) and md5(c) != atual:
            sys.exit(f"Ja existe {c} com outro conteudo. Confira antes de continuar.")
        shutil.copy2(alvo, c)
        if md5(c) != atual:
            sys.exit(f"Backup {c} nao confere. Parei sem alterar nada.")
        print(f"Backup ok: {c}")

    dados = bytearray(open(alvo, "rb").read())
    for off, antes, depois in trocas:
        if bytes(dados[off:off + len(antes)]) != antes:
            sys.exit(f"Bytes inesperados em 0x{off:X}. Parei sem alterar nada.")
        dados[off:off + len(depois)] = depois
    if hashlib.md5(dados).hexdigest() != final:
        sys.exit("O resultado calculado nao confere. Parei sem alterar nada.")
    with open(alvo, "r+b") as f:
        for off, _, depois in trocas:
            f.seek(off)
            f.write(depois)
    os.sync()
    novo = md5(alvo)
    print(f"MD5 novo: {novo}")
    if novo != final:
        sys.exit("ATENCAO: o MD5 final nao confere. Rode com --desfazer antes de iniciar o XP.")
    print("Pronto. Confira o SidSpeed no registro do XP (0 = S100, 1 = S200) e reinicie no XP.")


if __name__ == "__main__":
    main()
