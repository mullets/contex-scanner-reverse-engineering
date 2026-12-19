#!/usr/bin/env python3
"""Monta o pacote de instalacao do HP Designjet 815mfp a partir da recuperacao OFICIAL da HP.

Este repositorio nao contem nenhum arquivo da HP, da Contex ou da Microsoft. Este script pega
os arquivos que VOCE baixou do site da HP (REL24.1.part1.rar e REL24.1.part2.rar, recuperacao do
PC de painel das DesignJet T1200 HD MFP / 4500 / 815mfp) e monta, na sua maquina, a mesma pasta
de instalacao que usamos em 15/dez/2026:

  driver ctxhp.inf "hp 815 mfp (1394)" + CtxScsi.dll, JETimage 6.2.10, WIDEsystem 3.3.6,
  Scanner Maintenance 2.0.6, SCANtest6 7.2.8, bibliotecas Visual C++ 7.1 e 10,
  correcao do FireWire a S100 (scripts deste repositorio), os instaladores .bat e a pasta
  correcao-jetimage (configuracao de fabrica do JETimage tirada do usuario "scanneruser" da imagem,
  ifl.dll com as 2 correcoes de tools/jetimage-patch e corrigir-tudo-XP.bat).

Uso (Linux ou macOS):
  python3 montar_pacote.py PASTA_COM_OS_RAR PASTA_DE_SAIDA

Precisa do 7-Zip de linha de comando (7zz ou 7z) e, no Linux, do unrar (apt install unrar p7zip-full;
no macOS: brew install sevenzip, que ja abre RAR).
O registro do JETimage e exportado da imagem com a biblioteca regipy (pip install regipy);
sem ela, o pacote e montado sem o .reg e o JETimage pode pedir configuracao.
Uso pessoal: nao redistribua o pacote gerado (software e licenca da HP/Contex).
"""
import hashlib, os, shutil, subprocess, sys, tempfile

RAR = {  # SHA-256 dos arquivos oficiais
    "REL24.1.part1.rar": "8a183fd434dab20355ba55ad2bfe95ccbe3896ead236980b4e8636f90439e5c6",
    "REL24.1.part2.rar": "c7705192dab539cb1a5d8a2914f34de055019118d082cb343a1ab72e8d8cefea",
}
CONFERIR = {  # arquivos-chave dentro da imagem XPe (DEPLOYMENT/XPESYSTEM.7Z)
    "WINDOWS/INF/ctxhp.inf": "f96922928d2c6853bcd3114ce36c0215074995f55a5aa46bed38ee51f39fc765",
    "WINDOWS/system32/CtxScsi.dll": "8fe294fd85a95ef07a377a6c37c19174c3e2fbb7b213bed56dfabfbfcaa3c9e8",
    "WINDOWS/ctx_scan_2000.dll": "23736dd34cadf03988a9a9a3e3edee801f5433398895032a8530b8d79abe9480",
    "Program Files/HP/JETimage/JI.EXE": "15facccdf0a2bd633afb00294f242322ad6da4333743d56301858ddeaeadb94a",
    "Program Files/HP/WIDEsystem/WS.exe": "28f7a49042b84d28a2e1d4366af5a887e013ce144c0f54b7199b835d5bc9e123",
    "Program Files/HP/Scanner Maintenance/SM.exe": "f5bd846b99941423d60f4856cf64e5fcd69b48e043d8bb4546aabe4e774131d9",
    "Program Files/HP/SCANtest6/SCANtst6.exe": "1b52fac247ad479a27a3672287320c0b19749f6873cf6f3c041a6c1498afc7b2",
}
RUNTIME71 = ["MFC71.dll", "MFC71u.dll", "MFC71ENU.DLL", "MSVCR71.DLL", "Msvcp71.DLL", "atl71.dll"]
RUNTIME100 = ["msvcr100.dll", "msvcp100.dll", "mfc100.dll", "mfc100u.dll", "mfcm100.dll", "mfcm100u.dll",
              "mfc100enu.dll", "atl100.dll", "vcomp100.dll"]
PASTAS = ["Program Files/HP/JETimage", "Program Files/HP/WIDEsystem", "Program Files/HP/Scanner Maintenance",
          "Program Files/HP/SCANtest6", "Program Files/Common Files/ctx"]
AQUI = os.path.dirname(os.path.abspath(__file__))


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def sete():
    for n in ("7zz", "7z", "7za"):
        if shutil.which(n):
            return n
    sys.exit("Preciso do 7-Zip de linha de comando (7z ou 7zz).")


def run(cmd):
    print("+", " ".join(cmd))
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)


def exportar_registro(hive, destino):
    try:
        from regipy.registry import RegistryHive
    except ImportError:
        print("AVISO: regipy nao instalado; pacote sem registro-hp-jetimage.reg")
        return
    h = RegistryHive(hive)
    linhas = ["Windows Registry Editor Version 5.00", ""]
    esc = lambda s: s.replace("\\", "\\\\").replace('"', '\\"')
    def walk(k, path):
        linhas.append("[HKEY_LOCAL_MACHINE\\SOFTWARE%s]" % path)
        for v in k.iter_values():
            n = "@" if v.name in ("", "(default)") else '"%s"' % esc(v.name)
            t = v.value_type
            if t == "REG_DWORD":
                linhas.append("%s=dword:%08x" % (n, int(v.value)))
            elif t == "REG_SZ":
                linhas.append('%s="%s"' % (n, esc(str(v.value).split("\x00")[0])))
            else:
                val = v.value
                b = val if isinstance(val, (bytes, bytearray)) else bytes.fromhex(str(val)) if all(
                    c in "0123456789abcdefABCDEF" for c in str(val)) else b""
                linhas.append("%s=hex:%s" % (n, ",".join("%02x" % c for c in b)))
        linhas.append("")
        for s in k.iter_subkeys():
            walk(s, path + "\\" + s.name)
    for p in ("\\Ctx", "\\HP", "\\Contex"):
        try:
            walk(h.get_key(p), p)
        except Exception as e:
            print("AVISO: chave %s nao exportada (%s)" % (p, e))
    with open(destino, "w", encoding="utf-16") as f:
        f.write("\r\n".join(linhas) + "\r\n")


def exportar_hkcu_jetimage(ntuser, pasta):
    """Gera appl-fabrica.reg e ifl-printoptions.reg a partir do NTUSER.DAT do usuario de fabrica."""
    try:
        from regipy.registry import RegistryHive
    except ImportError:
        print("AVISO: regipy nao instalado; correcao-jetimage sem a configuracao de fabrica")
        return
    h = RegistryHive(ntuser)
    esc = lambda s: s.replace("\\", "\\\\").replace('"', '\\"')
    def gerar(raiz, destino):
        linhas = ["Windows Registry Editor Version 5.00", ""]
        def walk(k, path):
            linhas.append("[HKEY_CURRENT_USER\\Software\\Ctx\\Ji%s]" % path)
            for v in k.iter_values():
                n = "@" if v.name in ("", "(default)") else '"%s"' % esc(v.name)
                if v.value_type == "REG_DWORD":
                    linhas.append("%s=dword:%08x" % (n, int(v.value) & 0xffffffff))
                else:
                    linhas.append('%s="%s"' % (n, esc(str(v.value).split("\x00")[0])))
            linhas.append("")
            for sk in k.iter_subkeys():
                walk(sk, path + "\\" + sk.name)
        walk(h.get_key("\\Software\\Ctx\\Ji" + raiz), raiz)
        with open(destino, "w", encoding="utf-16", newline="\r\n") as f:
            f.write("\n".join(linhas) + "\n")
    gerar("\\Appl", os.path.join(pasta, "appl-fabrica.reg"))
    gerar("\\ifl", os.path.join(pasta, "ifl-printoptions.reg"))


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    fonte, saida = sys.argv[1], os.path.abspath(sys.argv[2])
    z = sete()
    for nome, h in RAR.items():
        p = os.path.join(fonte, nome)
        if not os.path.exists(p):
            sys.exit("Falta %s (baixe a recuperacao 24.1 no site de suporte da HP)." % p)
        print("Conferindo", nome)
        if sha(p) != h:
            sys.exit("SHA-256 de %s nao confere: arquivo diferente do oficial." % nome)
    tmp = tempfile.mkdtemp(prefix="hp241-")
    try:
        rar = os.path.join(fonte, "REL24.1.part1.rar")
        if shutil.which("unrar"):
            run(["unrar", "x", "-y", rar, tmp + os.sep])
        else:  # o p7zip das distribuicoes Linux costuma vir sem RAR; o 7zz oficial abre
            run([z, "x", "-y", "-o" + tmp, rar])
        run([z, "e", "-y", "-o" + tmp, os.path.join(tmp, "REL24.1.iso"), "DEPLOYMENT/XPESYSTEM.7Z"])
        os.remove(os.path.join(tmp, "REL24.1.iso"))
        img = os.path.join(tmp, "img")
        alvos = PASTAS + list(CONFERIR) + ["WINDOWS/ctx_scan_2000.ini", "WINDOWS/system32/CtxUsb.dll",
                                           "WINDOWS/system32/config/SOFTWARE",
                                           "Documents and Settings/scanneruser/NTUSER.DAT"]
        alvos += ["WINDOWS/system32/" + f for f in RUNTIME71 + RUNTIME100]
        run([z, "x", "-y", "-o" + img, os.path.join(tmp, "XPESYSTEM.7Z")] + alvos)
        for rel, h in CONFERIR.items():
            if sha(os.path.join(img, rel)) != h:
                sys.exit("Arquivo inesperado na imagem: %s" % rel)
        pk = os.path.join(saida, "HP-815mfp-instalacao")
        if os.path.exists(pk):
            sys.exit("%s ja existe." % pk)
        for d in ("driver", "runtime71", "runtime100", "scripts", "software/WINDOWS"):
            os.makedirs(os.path.join(pk, d))
        shutil.copy2(os.path.join(img, "WINDOWS/INF/ctxhp.inf"), os.path.join(pk, "driver"))
        shutil.copy2(os.path.join(img, "WINDOWS/system32/CtxScsi.dll"), os.path.join(pk, "driver"))
        for f in RUNTIME71:
            shutil.copy2(os.path.join(img, "WINDOWS/system32", f), os.path.join(pk, "runtime71"))
        for f in RUNTIME100:
            shutil.copy2(os.path.join(img, "WINDOWS/system32", f), os.path.join(pk, "runtime100"))
        for d in PASTAS:
            shutil.copytree(os.path.join(img, d), os.path.join(pk, "software", d),
                            ignore=shutil.ignore_patterns("*.pdb", "*.bsc"))
        for f in ("ctx_scan_2000.dll", "ctx_scan_2000.ini"):
            shutil.copy2(os.path.join(img, "WINDOWS", f), os.path.join(pk, "software/WINDOWS"))
        exportar_registro(os.path.join(img, "WINDOWS/system32/config/SOFTWARE"),
                          os.path.join(pk, "software", "registro-hp-jetimage.reg"))
        fw = os.path.join(AQUI, "..", "xp-ohci1394-s100")
        for f in ("ohci_s100.vbs", "sidspeed.vbs"):
            shutil.copy2(os.path.join(fw, f), os.path.join(pk, "scripts"))
        for f in ("instalar-XP.bat", "instalar-2000.bat", "desfazer-firewire.bat", "LEIA-ME-pacote.txt"):
            shutil.copy2(os.path.join(AQUI, f), pk)
        # correcao do JETimage (18/dez/2026): registro de fabrica, ifl.dll corrigido, componentes COM
        cj = os.path.join(pk, "correcao-jetimage")
        for d in ("jetimage", "driver", "scripts"):
            os.makedirs(os.path.join(cj, d))
        exportar_hkcu_jetimage(os.path.join(img, "Documents and Settings/scanneruser/NTUSER.DAT"),
                               os.path.join(cj, "jetimage"))
        if os.path.exists(os.path.join(pk, "software", "registro-hp-jetimage.reg")):
            shutil.copy2(os.path.join(pk, "software", "registro-hp-jetimage.reg"),
                         os.path.join(cj, "jetimage", "hklm-ctx.reg"))
        jp = os.path.join(AQUI, "..", "jetimage-patch")
        run([sys.executable, os.path.join(jp, "patch_ifl.py"),
             os.path.join(img, "Program Files/HP/JETimage/ifl.dll"), os.path.join(cj, "jetimage", "ifl.dll")])
        for f in os.listdir(os.path.join(pk, "driver")):
            shutil.copy2(os.path.join(pk, "driver", f), os.path.join(cj, "driver"))
        for f in ("ohci_s100.vbs", "sidspeed.vbs"):
            shutil.copy2(os.path.join(fw, f), os.path.join(cj, "scripts"))
        shutil.copy2(os.path.join(jp, "corrigir-tudo-XP.bat"), cj)
        shutil.copy2(os.path.join(AQUI, "desfazer-firewire.bat"), cj)
        print("\nPacote pronto em", pk)
        print("Copie a pasta para o Windows e rode instalar-XP.bat (ou instalar-2000.bat) como Administrador.")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
