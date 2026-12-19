# Pacote de instalação do HP Designjet 815mfp no Windows XP / 2000 — montado a partir da recuperação oficial da HP

Este repositório **não contém** arquivos da HP, da Contex nem da Microsoft. O script `montar_pacote.py` pega a recuperação que **você** baixa do site da HP e monta, na sua máquina, a pasta de instalação completa que usamos em 15/dez/2026 no iMac com XP (o scanner passou a funcionar pela FireWire).

## 1. Baixar da HP
Página de suporte da **HP DesignJet T1200 HD Multifunction Printer**, sistema **Windows XP**, seção de recuperação do PC do painel:
https://support.hp.com/br-pt/drivers/hp-designjet-t1200-hd-multifunction-printer/4119360

Arquivos (conferidos pelo script):

| Arquivo | Bytes | SHA-256 |
|---|---|---|
| REL24.1.part1.rar | 734 003 200 | 8a183fd434dab20355ba55ad2bfe95ccbe3896ead236980b4e8636f90439e5c6 |
| REL24.1.part2.rar | 326 864 959 | c7705192dab539cb1a5d8a2914f34de055019118d082cb343a1ab72e8d8cefea |

É a recuperação do PC de painel da geração 4500 (Windows XP Embedded SP3). Ela traz o driver de fábrica do 815mfp (`ctxhp.inf`, "hp 815 mfp (1394)") e o software de scanner da HP.

## 2. Montar (Linux ou macOS)
```
sudo apt install unrar p7zip-full python3-pip     # macOS: brew install sevenzip
pip install regipy                                 # para exportar o registro do JETimage
python3 montar_pacote.py PASTA_COM_OS_RAR PASTA_DE_SAIDA
```
Leva cerca de 1 minuto e meio e precisa de ~5 GB livres temporariamente. O script confere os hashes dos arquivos da HP e dos arquivos-chave extraídos, e só então monta `HP-815mfp-instalacao/`:

| Pasta | Conteúdo |
|---|---|
| `driver/` | `ctxhp.inf` + `CtxScsi.dll` (build 56424) |
| `software/` | JETimage 6.2.10, WIDEsystem 3.3.6, Scanner Maintenance 2.0.6, SCANtest6 7.2.8, `Common Files\ctx`, `ctx_scan_2000`, registro exportado da imagem |
| `runtime71/`, `runtime100/` | bibliotecas Visual C++ 2003 e 2010 da própria imagem |
| `scripts/` | correção do FireWire a S100 deste repositório ([../xp-ohci1394-s100](../xp-ohci1394-s100/)) |
| `instalar-XP.bat` | instala tudo de uma vez (backup duplo antes) |
| `instalar-2000.bat` | driver + WIDEsystem/SM/SCANtest6 (sem JETimage: exige VC++ 2010) |
| `desfazer-firewire.bat` | volta o driver FireWire original |

Testado em 15/dez/2026: o pacote montado pelo script é **idêntico arquivo a arquivo** (4 166 arquivos, SHA-256) ao que foi usado no iMac.

## 3. Instalar no Windows
Copie a pasta para o PC e rode **instalar-XP.bat** como Administrador; reinicie com o scanner ligado. Detalhes e limitações: `LEIA-ME-pacote.txt` dentro da pasta.

| Windows | Situação |
|---|---|
| XP SP3 32 bits | Testado: o scanner funciona |
| 2000 SP4 | Driver e programas instalam; **a correção de velocidade do FireWire ainda não existe** para o 2000 |
| 7 32 bits | Experimental: escolher antes o driver FireWire "Legacy"; os programas da HP não foram testados |
| 64 bits | Não suportado (driver FireWire alterado não carrega) |

**Uso pessoal.** O pacote gerado contém software e o número de licença do JETimage da HP: não redistribua.

Por que funciona: [docs/pt-BR/firewire-codigo-10-como-resolvemos.md](../../docs/pt-BR/firewire-codigo-10-como-resolvemos.md).

## Correção do JETimage (18/dez/2026)
O pacote gerado agora traz a pasta `correcao-jetimage`, que o `instalar-XP.bat` roda no fim: a configuração de fábrica do JETimage (exportada do usuário `scanneruser` da própria imagem da HP), o `ifl.dll` com as 2 correções de [../jetimage-patch](../jetimage-patch/) e o novo registro dos componentes COM a partir de Program Files. Como chegamos a isso: registro de testes de 18/dez.
