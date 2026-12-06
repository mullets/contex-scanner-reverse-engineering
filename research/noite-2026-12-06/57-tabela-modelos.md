# 57 — Tabela de modelos do firmware 6G (model-id-table)

Madrugada de 6/dez/2026. Análise estática do `6G_1094.bin` (nada gravado, nada executado). Não repete o relatório 35 (Config ROM e IDs do Windows) nem o 16 (Hawk). Acrescenta: o significado de cada campo do registro e a regra exata de casamento (HEX 0x378FC–0x37B05).

## Resumo

1. Cada registro da tabela diz: chave de ID, placa SU, placa IM, tipo de smart card, Model_ID, nome e câmera. O firmware só aceita um modelo se **chave, cartão e placa SU** baterem.
2. A placa FireWire **IMDB (0x0402) só aparece em dois modelos: "hp 815mfp" e "hp scanner 4200"**, os dois com placa SUCF e cartão HP (0x1840). Nenhum Contex Tx da tabela tem FireWire. Os Tx usam IMBA ou IMDA.
3. Por isso o 815mfp **não pode** se apresentar como um Chroma/Crystal Tx 40 só mudando configuração. Placa SU, placa IM e smart card são outros. O firmware daria erro e travaria.
4. O único "outro modelo" possível com o mesmo hardware é o **hp scanner 4200**. Mas ele usa o **mesmo INF e o mesmo driver** da Contex. Para os drivers não muda nada, e não resolve o Code 10.
5. Achado lateral: o casamento principal **não confere a placa IM**. Uma IMDA (SCSI) num 815mfp provavelmente seria aceita como "hp 815mfp".

## Achados

### 1. Campos de um registro (64 bytes, tabela em HEX CAE38–CC4F7, 72 registros, o último é "Basic scanner", ID FF)

| Posição | Conteúdo | Comparado com | Grau |
|---|---|---|---|
| byte 0 | ID do modelo (815mfp = 0x1B) | chave "KBD" guardada (`[0x485cc]`, impressa em "Switches: KBD: ..h") | FATO (0x37903, 0x37984) |
| bytes 1–2 | letras da placa SU: família ("C") e variante ("F" = SUCF) | família: `[0x49060]` via 0x3DD08; variante: "VAR" `[0x4925c]`, lida da porta 0x270 ou da memória (0x373B8–0x373E4) | FATO a comparação; DEDUÇÃO a origem exata da variante |
| bytes 4–5 | ID da placa IM (815mfp = 0x0402 = IMDB) | retorno de 0x5503C (lista de IDs no relatório 06) | FATO (0x37953, 0x3798A) |
| 0x0C | tipo de smart card (815mfp e 4200 = 0x1840; Contex = 0xBA51C ou 0xADD) | `[0x4882c]`, impresso em "Smart card scanner type: %X" | FATO (0x37908, 0x37948) |
| 0x10 | Model_ID (815mfp = 0x25), usado na Config ROM | — | FATO (relatório 35) |
| 0x12 / 0x1B | "Contex  " / nome com 16 letras | vira o texto da Config ROM | FATO (relatório 35) |
| 0x2C | câmera (815mfp: CBEA num registro, CBIA no outro) | não achei comparação nesta rotina | FATO o texto; NÃO VERIFICADO o uso |
| 0x3C | marca "trocar para o registro seguinte" | se = 1, o seguinte tem o mesmo ID e o bit 0x20 da chave "SCSI" está apagado, usa o seguinte ("Changed model due to switch setting.") | FATO (0x37ABE–0x37AEC) |

- **DEDUÇÃO**: 0xBA51C e 0xADD parecem "BASIC" e "ADD" escritos em hexadecimal. Batem com os modelos sem e com "+" (versão com mais recursos).
- **FATO**: o Model_ID não é único. 0x25 e 0x26 servem tanto a "hp 815mfp"/"hp scanner 4200" (SUCF) quanto a "COUGAR Sx 25"/"COUGAR Sx 25+" (SUCM).
- **NÃO VERIFICADO**: as regras citam câmeras CBE/CBF no 815mfp. O registro cita CBEA/CBIA. Não sei se o texto da câmera controla algo.

### 2. Como o firmware escolhe o modelo (HEX 0x378FC–0x37A9D)

Ele percorre a tabela em até seis passadas. A primeira que achar decide.

| Passada | Exige | Resultado | Grau |
|---|---|---|---|
| 1 | ID + cartão + variante SU + família SU | aceita o modelo, sem erro (**não confere a placa IM**) | FATO |
| 2 | ID + cartão + IM + variante (família errada) | "HARDWARE NOT SUPPORTED..." + erro 88 "SU board type is wrong" | FATO (0x37A5D) |
| 3 | ID + IM + cartão (variante errada) | "HARDWARE NOT SUPPORTED..." e reinício em modo download | FATO (0x384C8) |
| 4 | ID + IM (cartão errado) | erro 149 | FATO (0x379FE) |
| 5 | só o ID | erro 83 "IMx, wrong board version installed" | FATO (0x37A3B) |
| 6 | nada | erro 147 "Invalid Scanner ID Switch setting" e registro padrão | FATO (0x37A0A–0x37A4B) |

- **FATO** (relatório 14): 83, 88, 147 e 149 são erros "travados". Levam ao laço "ini system failed to initialize". O modo download aparece no Windows como `SCANNER_BOOT` (relatório 35).

### 3. Tabela resumida (só o que importa para a CAMP)

| Modelo (ID) | Placa SU | Placa IM | Cartão | Câmera |
|---|---|---|---|---|
| **hp 815mfp (0x1B)** | SUCF | **IMDB 0x0402 (FireWire)** | 0x1840 | CBEA / CBIA |
| **hp scanner 4200 (0x25)** | SUCF | **IMDB 0x0402** | 0x1840 | CBEA |
| hp cc800ps (0x18) | SUCA | IMBB 0x0202 | 0x1840 | CBEA |
| HP 4500 Scanner (0x31) | SUEA | IMEB 0x0502 | 0xBA51C | CBKA |
| CHROMA Tx 40 / 40+ (0x20) | SUCB | IMBA 0x0201 ou IMDA 0x0401 | 0xBA51C / 0xADD | CBFA |
| CRYSTAL Tx 40 / 40+ (0x21) | SUCC | IMBA ou IMDA | 0xBA51C / 0xADD | CBFA |
| COUGAR / CHAMELEON / PREMIER Tx 36 | SUCB / SUCC / SUCG | IMDA 0x0401 | 0xBA51C / 0xADD | CBFA |
| HC68A / HC68A+ (0x29) | SUCL | IMEA 0x0501 | 0xBA51C / 0xADD | "XXXX" |
| HAWKEYE Cx 36 (0x2E), Mx 36 (0x36) | SUCL / SUCN | IMEA 0x0501 | 0xBA51C / 0xADD | CBKA |

Os outros modelos (Cougar/Chameleon 25 e 36, Premier 36, ACS4600, Magnum XL 54, linhas Sx, XL 42 e HS) não usam SUCF nem IMDB. Fonte: `/home/claude/fw/tools/models2.py`, sobre o firmware local (não publicar).

- **FATO**: nenhum registro com FireWire (IMDB) é Contex. A FireWire, nesta família, foi feita só para a HP.
- **DEDUÇÃO**: o HC68A desta tabela é um registro antigo ou provisório (câmera "XXXX", placa SUCL e IMEA). O guia do Hawk cita placas SUF e IMG (relatório 16), e a placa IMG não está na lista de IDs do 1094 (relatório 06). O Hawk precisa do firmware v79, não do 1094.

### 4. O 815mfp poderia se apresentar como um Contex Tx comum?

- **FATO** (passadas acima): para virar "CHROMA Tx 40" seriam precisos chave 0x20, cartão Contex (0xBA51C), placa SUCB e IM IMBA/IMDA. A SUCF01 + IMDB + cartão HP não casa em nada além da passada 5. Resultado: erro 83 e laço de inicialização.
- **DEDUÇÃO**: não é uma "trava de configuração". É outro conjunto de placas e outro cartão. Na prática seria montar outro scanner.
- **FATO** (passada 1 + tabela): com o mesmo hardware, só a chave 0x25 casa outro modelo, o "hp scanner 4200". Não propomos gravar a chave. Ela fica guardada na SafeRam ("Using stored KBD switch setting").

### 5. O que mudaria nos drivers

- **FATO** (`research/equivalentes-erros/08-asia.md`, INF da Contex de 2002): o mesmo INF traz `SBP2\Contex__&HP_815MFP_______&CmdSetId104d8` e `SBP2\Contex__&HP_SCANNER_4200_&CmdSetId104d8`. É o mesmo pacote e o mesmo comando (104d8).
- **DEDUÇÃO**: virar "4200" só troca o texto do ID. Não traz driver novo. Quem quiser o driver do 4200 pode escolhê-lo à mão para o 815mfp, como fez o pgodfrey (relatório 02).
- **FATO** (relatório 02): a página arquivada da HP para o Scanner 4200, de 2012, listava Vista e Vista 64. **NÃO VERIFICADO**: se esse pacote tinha algo além do INF da Contex. Os arquivos não foram arquivados.
- **DEDUÇÃO**: o Code 10 não vem da identidade do modelo. O relatório 35 já mostrou que o ID casa com o INF. Mudar o modelo não mexe no login SBP-2.
- **NÃO VERIFICADO**: o INF também tem "hp Great Wall (1394)" = GD67M e "hp cc800ps+". Nenhum dos dois está na tabela do 1094 ("hp cc800ps" está, sem o "+"). Devem ser de outro firmware.

### 6. Achado lateral: placa IMDA num 815mfp

- **FATO**: a passada 1 não confere o ID da placa IM, e a rotina não volta a ler o campo IM do registro escolhido (nenhuma referência a `0x48650` no código).
- **DEDUÇÃO**: um 815mfp com IMDA (SCSI) seria aceito como "hp 815mfp", sem o erro 83. A tarefa `sci` carregaria o driver da IMDA pelo ID da placa (relatório 06). Isso reforça o caminho SCSI dos relatórios 05, 41 e 42.
- **NÃO VERIFICADO**: se o WIDEsystem tem entrada SCSI para "hp 815mfp". O "(1394)" no nome do INF sugere que existia outra variante.

## O que isso muda para a CAMP

1. **Abandonar a ideia de "fazer o 815mfp passar por Contex Tx".** Exige outras placas e outro cartão. Não ajuda o Code 10.
2. **No console, conferir quatro linhas a cada partida** (só leitura): "Hardware: SU...", "Switches: KBD..", "Smart card scanner type:" e a linha da placa IM. O esperado é SUCF, KBD 1Bh, 1840 e IMDB. Qualquer outro valor explica um erro 83/88/147/149 ou o modo download. É um bom item para a lista branca do relatório 56.
3. **Se aparecer uma IMDA à venda** (relatório 41): é um teste com boa chance. O firmware não deve recusar a placa pelo modelo.
4. **Drivers:** o driver do "hp scanner 4200" pode ser escolhido à mão para o 815mfp. Não é preciso mudar nada no scanner.

## Fontes

- Firmware local `/home/claude/fw/out/6G_1094.bin` (arquivo do fabricante, **não publicar**). Rotinas: 0x37818–0x37B05 (casamento), 0x384C8 (modo download), 0x3DD08 (família SU), 0x373B8–0x373E4 (variante SU, porta 0x270), tabela CAE38–CC4F7, tabela de desvios 0x384E4. Ferramentas: `/home/claude/repo/tools/links/fwq.py`, `/home/claude/fw/tools/models2.py`.
- Relatórios desta pasta: 02 (drivers HP/pgodfrey), 06 (IDs das placas IM), 14 (erros travados), 16 (Hawk), 35 (Config ROM e INF).
- `/home/claude/repo/research/equivalentes-erros/08-asia.md` (IDs do INF Contex de 2002, via driveridentifier.com).
- Não fiz pesquisa nova na web. O tema se resolve no firmware e nos relatórios anteriores.
