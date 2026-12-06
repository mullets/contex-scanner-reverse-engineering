# 19 - Console serial de manutenção nos scanners Contex

Pesquisa de 5→6/dez/2026. Só leitura. Pergunta: existe documentação pública, ou relato de técnico, sobre um terminal serial de manutenção nos Contex (família Tx, G600, HD, Cougar/Chameleon, IQ)? Comparado com `research/j12-console/` e `analysis/pt-BR-raw/console.md`.

## Resumo

1. **Não achei nenhuma fonte pública que descreva o console serial**: nem conector, nem nível, nem velocidade, nem comandos (`hello`, `show ...`, `selftest`). Nenhum técnico relata ter usado.
2. Os manuais de serviço da Contex mandam usar só o **SCANtest** (PC ligado por FireWire, SCSI ou USB) e o Scanner Maintenance. Nenhum cabo serial aparece na lista de equipamentos nem na de ferramentas especiais.
3. Um único ponto externo bate com o nosso estudo: o diagrama de blocos oficial da placa SUC mostra um bloco **"SERIAL INTERFACE"** ligado ao 386EX.
4. Resultado: **nenhum comando do console tem confirmação externa.** A lista de comandos seguros continua valendo só pela leitura do firmware. A primeira sessão deve ser "só escutar".
5. Achados úteis de quebra: o modo boot entra pelo painel, sem console; o SCANtest Test 1 mostra os mesmos campos do `who are you`; o Hawk-Eye G36 (HC68A) usa outra placa (SUF), então o estudo do J12 não vale direto para ele.

---

## Achados

### A. O que os manuais oficiais da Contex dizem

| # | Achado | Rótulo e fonte |
|---|---|---|
| A1 | Existe um manual técnico de serviço da família certa: FSG/MTM/001 (rev. 2.4, 060511). Ele cobre Cougar 25/36, Chameleon 25/36, Chameleon Premier 36, **Chroma Tx 40, Crystal Tx 40**, Cougar/Chameleon/Premier Tx 36, Magnum XL 54 (códigos GA67D a GM67D). | FATO. [Scribd FSG-TSM-001-2-4](https://www.scribd.com/document/252620203/FSG-TSM-001-2-4) (prévia até a pág. ~54); [ManualsLib, mesmo manual](https://www.manualslib.com/manual/1216078/Contex-Cougar-36.html) |
| A2 | Equipamento exigido pelo manual: multímetro (>10 MΩ) e um PC com **SCANtest 6 e Scanner Maintenance**, ligado por IEEE 1394 ou SCSI. Não cita terminal nem cabo serial. | FATO. Scribd FSG/MTM/001, seção 3 ("Required Test Equipment") |
| A3 | Capítulo 12, "Special Service Tools": só lista padrões ópticos, padrões de foco e folhas de calibração. Nenhum cabo. | FATO. [ManualsLib pág. 197](https://www.manualslib.com/manual/1216078/Contex-Cougar-36.html?page=197) |
| A4 | Fig. 3-9, diagrama de blocos da SUC: ao lado do "386 EX" aparecem os blocos "KEYBOARD INTERFACE" e **"SERIAL INTERFACE"**. O texto do manual não explica para que serve. | FATO (texto extraído da figura). Scribd FSG/MTM/001, pág. 46 |
| A5 | "Os três LEDs de sinal da placa SUC são só para depuração"; o padrão deles não serve para diagnóstico geral. | FATO. Scribd FSG/MTM/001, seção da SUC; igual no FSH/TSG |
| A6 | Testes do SCANtest 6 (cap. 10): 1 Informação do scanner, 2 LEDs, 3 Teclas, 4 Sensores de original, 5 Lâmpada, 6 Motor, 7 Hardware completo, 9 Ajuste de câmera, 11 Stitching e alinhamento vertical, 12 Escala Y, 13 Pôr o scanner em modo de teste, 20 Ruído, 21 SCANdump, 27 Assistente de câmera, 28 Sensor da guia, 30 Calibrar ATAC. | FATO. [ManualsLib pág. 176](https://www.manualslib.com/manual/1216078/Contex-Cougar-36.html?page=176), [178](https://www.manualslib.com/manual/1216078/Contex-Cougar-36.html?page=178), [181](https://www.manualslib.com/manual/1216078/Contex-Cougar-36.html?page=181) |
| A7 | Test 1 mostra: modelo, versão/data/build do firmware, revisão e data do FPGA, revisão e data do boot code, chave de ID, ID SCSI, número de série e horas de lâmpada. Também serve para **gravar** o número de série na flash da SUC. | FATO. ManualsLib pág. 176 |
| A8 | Test 21 cria o arquivo SCANdump.con (perfis de luz e outros dados), que se abre com o SCANview 6. | FATO. ManualsLib pág. 181 |
| A9 | Modo boot sem console, nos Gx67D ("On All Scanners"): desligar na chave traseira, segurar a tecla Power do painel e religar a chave. LED Power vermelho e os outros piscando = modo boot. | FATO. [ManualsLib GX67D pág. 31](https://www.manualslib.com/manual/883454/Contex-Gx67d.html?page=31) |
| A10 | Manual FSH/TSG/001 (HA68A, HB68A, **HC68A**). O HC68A usa a placa controladora **SUF** (marcação SUFBdd), e não a SUC. A lista de equipamentos também é só multímetro + PC com SCANtest + USB/1394. Para forçar o modo boot: chave SW7 da placa CRB em ON. | FATO. [Scribd FSHTSG1(1.0)](https://www.scribd.com/document/272729363/FSHTSG1-1-0-contex-scanner-sm) |
| A11 | Modelos novos (IQ 2400/4400, IQ Quattro): o serviço passou para o "WIDEsystem Service", com 17 testes, inclusive **42 Backup Calibration and Statistics** e **43 Restore**. Não cita terminal serial. | FATO. [ManualsLib IQ 2400 pág. 77](https://www.manualslib.com/manual/1342846/Contex-Iq-2400.html?page=77) |
| A12 | Manuais de serviço do SD3600 e do HD Ultra X 6000: nenhuma menção a serial, terminal, RS-232 ou console (busca no texto disponível). | FATO (busca negativa). [SD3600](https://www.manualslib.com/manual/842408/Contex-Sd3600.html), [HD Ultra X 6000](https://www.manualslib.com/manual/2986886/Contex-Hd-Ultra-X-6000.html) |

### B. Buscas sem resultado

- Frases exatas do firmware ("My vocabulary is", "show scsi status", "show saferam", "who is odin"): **zero resultados** ligados a scanners. FATO (busca negativa, web e índice de código).
- Fóruns de técnicos (EEVblog, Badcaps, Copytechnet, Vogons), buscas em inglês e alemão, e com "815mfp", "GB67M", "Chroma Tx": **nenhum relato** de console serial em Contex, Vidar ou HP. FATO (busca negativa).
- Manual de serviço HP do scanner 4500 (fabricado pela Contex): não consegui ler. Um link exige login, o outro dá erro 404. NÃO VERIFICADO.
- O PDF completo do FSG/MTM/001 (258 páginas) existe no elektrotanya.com, mas o download passa por página com anúncios e captcha. Não baixei (regra: sem formulários). O capítulo 10 dá para ler página a página no ManualsLib.

### C. Comparação com o que já sabemos (`j12-console`, `console.md`)

| Ponto | Nosso estudo (firmware 6G_1094) | Fonte externa | Situação |
|---|---|---|---|
| Existe uma UART na SUC | SIO1 do 386EX, IC48 tipo 3222 | Bloco "SERIAL INTERFACE" no diagrama oficial (A4) | **Confirmado em parte**: a interface existe; o uso como console não é citado |
| Conector J12, 3 vias, −5,6 V | Medido e fotografado | Nada | Só nosso |
| Nível RS-232 | Dedução pelo IC48 e pela medida | Nada | Só nosso |
| ~111 607 baud, 8N1, CR | Lido no código | Nada | Só nosso |
| `hello`, `show ...`, `who are you` | 164 comandos lidos | Nada | Só nosso |
| Dados do `who are you` | Modelo, SU, série, carimbos de firmware e boot code | SCANtest Test 1 mostra o mesmo tipo de dado (A7) | DEDUÇÃO: o SCANtest lê pela interface (1394/SCSI) a mesma informação que o console imprime |
| `boot mode` (comando) | Grava a SafeRam e reinicia em DOWNLOAD | Modo boot pela tecla Power (A9) | Há caminho oficial sem console |
| `selftest` | Grava SafeRam e reinicia a frio (PROIBIDO) | "Self test" dos manuais é o autoteste normal de toda partida | Nomes iguais, coisas diferentes |
| `test mode` | PROIBIDO | SCANtest Test 13 põe o scanner em modo de teste | DEDUÇÃO: o SCANtest manda a mesma ordem pela interface |
| Menu oculto numerado ("Run test:") | Testes 1 a 40 e 99; o 23 grava a EEPROM | SCANtest tem testes 1 a 30 com **outra numeração** (A6) | Não confundir (ver alertas) |
| Backup | Sem despejo bruto pelo console | Só os IQ novos têm "Backup Calibration and Statistics" (A11); o SCANtest 6 da família Tx não tem | Reforça: backup do 815mfp só lendo os chips |

---

## Comandos seguros (só leitura) confirmados por fonte externa

**Nenhum.** Nenhuma fonte pública cita um comando de console da Contex.

A lista de comandos seguros de `research/j12-console/02-comandos-e-protocolo.md` (seção 2.1) continua sendo a referência. A base dela é **só a leitura do firmware**. A confirmação vai vir da primeira sessão de bancada, não da internet.

Ordem que continua fazendo sentido (do nosso estudo, não de fonte externa): primeiro só escutar o boot; depois `hello`, `who are you`, `show errors`, `show status`, `show trace`, `show saferam` e `show scsi status`.

---

## Alertas

1. **Sem rede de proteção externa.** Ninguém publicou que esse console é seguro. Começar só escutando (fio de recepção + terra) continua obrigatório.
2. **`selftest` não é só leitura.** No firmware ele grava a SafeRam e reinicia (lista PROIBIDO). O "self test" dos manuais é outra coisa: o autoteste de toda partida.
3. **Não use a numeração do SCANtest para adivinhar o menu oculto.** No SCANtest o 4 é teste de sensor; no menu oculto o 4 move o motor e o 23 grava a EEPROM. Nunca começar linha com dígito.
4. **Funções de gravação existem também no SCANtest** (Test 1 grava o número de série; há reset do contador da lâmpada). Se um dia o SCANtest aparecer, as mesmas regras de "nada que grave antes do backup" valem.
5. **O estudo do J12 não vale direto para o Hawk-Eye G36.** O HC68A usa a placa SUF (A10), outra controladora. Console, conector e velocidade podem ser diferentes. NÃO VERIFICADO.
6. **"J" se repete em placas diferentes.** A LME também tem conectores J10, J11 etc. Conferir sempre que o J12 em questão é o da SUCF01, ao lado do GND3.
7. **LEDs da SUC:** a Contex diz que o padrão é só para depuração e não documenta o significado. Não tirar conclusão deles sem o código.
8. **Modo boot pela tecla Power (A9):** documentado para os Gx67D. O 815mfp tem painel próprio da HP; não sei se a combinação funciona nele. NÃO VERIFICADO. E modo boot serve só para regravar firmware: não usar à toa.

---

## O que isso muda para a CAMP

1. **Nada muda no plano do J12.** Seguir `03-procedimento-de-bancada.md`: identificar pinos, escutar o boot, mandar o log (sem número de série).
2. **Vale a pena ter o manual FSG/MTM/001 completo.** Ele cobre exatamente o Chroma/Crystal Tx 40 (o 815mfp): tensões da SUC e da LME, pontos de teste, fiação primária e secundária (cap. 11). Rafael pode baixar à mão no elektrotanya (258 páginas, 5,5 MB) ou ler o capítulo 10 no ManualsLib. Útil também para o defeito de partida.
3. **Para o G36, usar o FSH/TSG/001** (cobre o HC68A, placa SUF). Ele traz o modo boot pela chave SW7 da placa CRB.
4. **Procurar o SCANtest 6 / SCANview 6.** É a ferramenta oficial de diagnóstico desta geração. Roda por FireWire, e o iMac com FireWire TI já enxerga o scanner. Não achei download público; pode estar com revendedores Contex/HP. Se aparecer, usar primeiro só Test 1 (informação), Test 7 (hardware) e Test 21 (SCANdump), que leem. DEDUÇÃO: quais deles gravam algo não está documentado.
5. **Registrar no repositório** (quando o Rafael quiser): "nenhuma fonte externa confirma o console; base = firmware". Assim ninguém trata a lista de comandos como documentação oficial.

---

## Fontes

- Contex FSG/MTM/001 rev. 2.4 (família Cougar/Chameleon/Tx/XL), prévia: https://www.scribd.com/document/252620203/FSG-TSM-001-2-4
- Mesmo manual no ManualsLib (capítulos 10 e 12): https://www.manualslib.com/manual/1216078/Contex-Cougar-36.html (págs. 176, 178, 181, 197)
- PDF completo (download manual, com captcha): https://elektrotanya.com/contex_cougar25_36_tx36_chameleon25_36_tx36_chroma-tx40_xl42_premier-tx_crystal-xl42_magnum-xl54_wide_format_scanner_rev.2.4.pdf/download.html
- Contex FSH/TSG/001 (HA68A/HB68A/HC68A): https://www.scribd.com/document/272729363/FSHTSG1-1-0-contex-scanner-sm
- Contex GX67D Operator's Manual, modo boot: https://www.manualslib.com/manual/883454/Contex-Gx67d.html?page=31
- Contex IQ 2400 TSM, WIDEsystem Service: https://www.manualslib.com/manual/1342846/Contex-Iq-2400.html?page=77
- Contex SD3600 TSM: https://www.manualslib.com/manual/842408/Contex-Sd3600.html
- Contex HD Ultra X 6000 TSM: https://www.manualslib.com/manual/2986886/Contex-Hd-Ultra-X-6000.html
- Contex XD2490 SM (SCANtest, apêndice A): https://www.manualslib.com/manual/840863/Contex-Xd2490.html?page=31
- Arquivos locais comparados: `/home/claude/repo/research/j12-console/README.md`, `01-hardware-e-adaptador.md`, `02-comandos-e-protocolo.md`; `/home/claude/repo/analysis/pt-BR-raw/console.md`
