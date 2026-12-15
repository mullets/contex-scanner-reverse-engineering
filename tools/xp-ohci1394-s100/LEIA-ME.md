# XP: forçar S100/S200 no FireWire (ohci1394.sys) — HP Designjet 815mfp / Contex

## O problema

O scanner (PHY anuncia S400) **não responde a S400**; responde a S200 e S100. O Windows XP fala com ele a S400 → login SBP-2 sem resposta → evento sbp2port ID 4 (C0040004 / 0x438 / C0000185) → **Código 10**.

O valor `SidSpeed` do registro (correção da Microsoft para FireWire 800) **não resolve sozinho**: no `ohci1394.sys` do XP SP3 ele só rebaixa nós que anunciam 1394b. Análise completa: [research/firewire-2026-12-08/17-sidspeed-ohci1394-xp.md](../../research/firewire-2026-12-08/17-sidspeed-ohci1394-xp.md).

## A correção

Alterar 4 bytes do `ohci1394.sys` (2 no código + 2 no checksum) para o `SidSpeed` valer para **todos** os nós. Testado em 15/dez/2026 num iMac com XP SP3 (Agere FW323): o Windows passou a comunicar com o scanner.

**Este pacote não contém nenhum arquivo da Microsoft.** O script altera o arquivo que já está no seu XP, e só se o MD5 for de uma versão conhecida:

| Versão do ohci1394.sys | MD5 original | MD5 depois |
|---|---|---|
| 5.1.2600.5706 (correção KB de nov/2008) | 2553f7c60b8d291b5a812245e6d4da6e | 8868b181aaaf2a78231856677888d52d |
| 5.1.2600.5512 (XP SP3 original) | ca33832df41afb202ee7aeb05145922f | 0349189f74f862e0c392524bbf42f26f |

Outra versão → o script não altera nada.

## Passo a passo

Faça pelo **Linux** (pendrive live), com o **XP desligado** (não hibernado). Assim a Proteção de Arquivos do Windows não percebe a troca.

1. Descubra a partição do XP e monte para escrita:
   ```
   lsblk -f
   sudo mkdir -p /mnt/xp
   sudo mount -t ntfs3 /dev/sdaX /mnt/xp
   ```
2. Confira a versão (não grava nada):
   ```
   python3 patch_ohci1394.py /mnt/xp --conferir
   ```
3. Aplique (faz duas cópias do original em `C:\backup-ohci1` e `C:\backup-ohci2`, confere tudo antes e depois):
   ```
   sudo python3 patch_ohci1394.py /mnt/xp
   sync
   sudo umount /mnt/xp
   ```
   Guarde também uma terceira cópia do original fora do disco.
4. No XP, `regedit`: `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Enum\PCI\<sua controladora FireWire>\<instância>\Device Parameters` → DWORD **`SidSpeed`**:
   - `0` = S100 (o que foi testado);
   - `1` = S200.
   Sem o valor, o driver usa 0.
5. Reinicie no XP. O scanner deve aparecer sem o triângulo amarelo (driver ctxhp.inf "hp 815 mfp (1394)" ou o do WIDEsystem).

**Sem python3?** Versão 5706 com `dd` (confira o MD5 antes e depois):
```
printf '\xb5\x1c' | sudo dd of=/mnt/xp/WINDOWS/system32/drivers/ohci1394.sys bs=1 seek=$((0x128)) conv=notrunc
printf '\x90\x90' | sudo dd of=/mnt/xp/WINDOWS/system32/drivers/ohci1394.sys bs=1 seek=$((0x3ad)) conv=notrunc
```
Para a 5512, troque `\xb5\x1c` por `\x34\x6d`.

## Desfazer

```
sudo mount -t ntfs3 /dev/sdaX /mnt/xp
sudo python3 patch_ohci1394.py /mnt/xp --desfazer
sync
sudo umount /mnt/xp
```

## Efeitos e riscos

- **Todos** os aparelhos FireWire ligados nessa controladora passam a usar a velocidade do `SidSpeed` (S100 = mais lento para discos, câmeras etc.).
- É um driver da Microsoft modificado (sem assinatura válida). O XP de 32 bits carrega normalmente; se não subir, desfaça pelo Linux.
- Não mexe no scanner nem no firmware dele.
