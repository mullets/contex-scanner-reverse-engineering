# Ferramenta de login SBP-2 (Mac OS X 10.6)

`sbp2_leitura.c` testa se o HP Designjet 815mfp aceita o login SBP-2 pelo FireWire de um Mac com Snow Leopard, e o que ele responde aos primeiros comandos. É a mesma pergunta que o `sg_inq` / `sg_turs` / `sg_requests` respondem no Linux.

## Segurança
- Sem argumentos: só lista as LUNs SBP-2 no IORegistry. Não abre a LUN nem manda nada.
- `--login`: login, INQUIRY, REQUEST SENSE, TEST UNIT READY, REQUEST SENSE e logout. São todos comandos de leitura. Nada é gravado no scanner. O REQUEST SENSE lê o erro pendente da sessão (e o limpa, como manda o SCSI).
- A listagem inclui o GUID do scanner: não publicar.

## Compilar e rodar
Precisa do Xcode 3.2 (DVD do Snow Leopard → Optional Installs → Xcode.mpkg) ou do Xcode 3.2.6 (exige 10.6.6 ou superior).

```
gcc -arch i386 -Wall -o sbp2_leitura sbp2_leitura.c -framework IOKit -framework CoreFoundation
./sbp2_leitura
./sbp2_leitura --login
```

## Como ler
| Resultado | Leitura |
|---|---|
| `open da LUN: 0x...` diferente de 0 | outro driver segura a LUN, ou a interface não abriu |
| login sem resposta / IOReturn ≠ 0 | o scanner não aceita o login: Code 10 nasce no login |
| login OK, INQUIRY traz "Contex"/"hp 815mfp" | o caminho SBP-2 funciona |
| REQUEST SENSE com chave 0x4 (HARDWARE ERROR) | scanner travado em erro de hardware (H4), coerente com o painel |
| chave 0x2 (NOT READY) | scanner ainda iniciando ou esperando algo (câmera, lâmpada) |
| chave 0x0 e TEST UNIT READY GOOD | scanner pronto: o problema fica no driver/Windows |

Estado: escrito em 7/dez/2026 sem compilar (não há macOS 10.6 no ambiente de desenvolvimento). Os nomes vêm do IOFireWireSBP2Lib.h do SDK 10.6; se o gcc reclamar de algum, corrigir pelo header em `/System/Library/Frameworks/IOKit.framework/Headers/sbp2/`.
# Verificação offline da Config ROM

O novo [verificador de CRC](CRC-LEIAME.md) trabalha apenas com arquivos salvos e foi executado no log público de 7/dez: os quatro blocos completos conferem; o cabeçalho fica inconclusivo porque o GUID foi omitido. A ferramenta não toca no scanner. Os programas de acesso ao hardware descritos abaixo são outra categoria de teste.

