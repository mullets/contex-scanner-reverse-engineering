# 06 – Placas de interface USB da Contex e a troca da IMDB01

Data: 5→6/dez/2026. Rótulos: **FATO** (com fonte), **DEDUÇÃO**, **NÃO VERIFICADO**.

## Resumo

1. O próprio firmware do nosso scanner (6G_1094) já reconhece placas USB. Ele lê o ID da placa e carrega o driver certo: USB 1.1 (chip ISP1181) ou USB 2.0 (chip NET2270). Não há trava por modelo nessa parte do código.
2. A melhor candidata não é a IMGA nem a IMHA. São a **IMFA** (Cougar/Chameleon Sx 25) e a **IMEA** (Chroma/Crystal XL 42), com FireWire + USB 2.0, da mesma família SUC que a nossa. A IMGA e a IMHA são da geração seguinte (G600, placa SUF), e o firmware não tem o nome delas.
3. Todas as placas IM têm o mesmo barramento até a SUC e a mesma alimentação (5,3 V e 3,3 V). A Contex mudou de interface três vezes no mesmo chassi (USB 1.1 → FireWire → FireWire + USB 2.0). Ninguém relata ter feito essa troca num HP. É viável no papel, mas falta testar.

## Achados

### 1. Em quais modelos cada placa ia

| Placa | Interface | Modelos | Placa principal | Rótulo e fonte |
|---|---|---|---|---|
| IMBA (6734D001R01) | SCSI + USB 1.1 | Cougar 25, Cougar 36 | SUCA | FATO: FSG/TSM/001 §3.8.4; SOG/PLS/013 |
| IMBB (6734D002R01) | USB 1.1 | Chameleon 25/36, Chameleon Premier 36 | SUCA, SUCD | FATO: idem |
| IMCA (6631D001R01) | FireWire + USB 1.1 | não achei o modelo | ? | FATO: nome e P/N (contexparts); modelo NÃO VERIFICADO |
| IMDA (6740D001R01) | SCSI + FireWire | Chroma/Crystal Tx 40, Cougar/Chameleon/Premier Tx 36, Magnum XL 54 | SUCB, SUCC, SUCG, SUCH | FATO: FSG/TSM/001 §3.9.4 |
| **IMDB** (a nossa) | só FireWire | HP 815mfp / 4200 (exclusiva HP) | SUCF | FATO: foto; firmware |
| **IMEA** (6835A001R01) | FireWire + USB 2.0 | Chroma XL 42, Crystal XL 42 (Vidar Atlas P42 / Select P42) | SUCM, SUCL | FATO: FSG/MTM/002 §2 e §3.6.4; contex.com |
| **IMFA** (6743D001R01) | FireWire + USB 2.0 | Cougar Sx 25, Chameleon Sx 25 (Vidar Atlas SP25 / Select SP25) | SUCM, SUCL | FATO: FSG/MTM/002 §2 e §3.7.4; contex.com |
| IMGA (6841A001R01) | FireWire + USB | Chroma/Crystal HS 42 (lista de 2006); depois G600: Chroma, Crystal e Magnum G600 (GS–GX67D) | SUFA, SUFB… | FATO: SOG/PLS/013; FSG/TSG/001 §3.7.3; contex.com |
| IMHA (6746D001R01) | FireWire + USB | Toucan G25 / Vidar Lynx 25e (GY67D); a loja também a lista na página do HD2530 | SUF | FATO: FSG/TSG/001 §3.8.3; wholesalescanners |

- **FATO**: o contexparts lista como descontinuadas a IMBA, a IMBB, a IMCA, a IMGA e a IMHA. A IMEA e a IMFA não aparecem nessa lista nem em outras buscas.
- **FATO**: o HD2530 da wholesalescanners lista a IMHA por US$ 873.
- **FATO**: o guia de operação da 6ª geração (2006) descreve o **HC68A (Hawk-Eye G36 / Nova 36e)** como "FireWire and USB". O conector do painel desse modelo aparece como "USB AUX FIREWIRE FIREWIRE".

### 2. O que o firmware 6G_1094 aceita (análise local, sem publicar o arquivo)

- **FATO** (rotina que imprime o tipo de placa, HEX 0x5503C): o ID lido em 0x17FC escolhe a mensagem e o driver. IDs: 0x101 IMAA, 0x102 IMAB, 0x103 IMAC, 0x201 IMBA, 0x202 IMBB, 0x301 IMCA, 0x401 IMDA, **0x402 IMDB**, 0x501 IMEA, 0x502 IMEB, **0x701 IMFA**. Qualquer outro ID cai em "IM board NOT known", com a dica de que pode ser uma placa SUD.
- **FATO** (HEX 0x54BBC–0x54D92 e tabela em 0x54F30): drivers por posição (slot):
  - IMDB: só a posição 1, com driver FireWire.
  - IMBA/IMBB: USB 1.1 na posição 1.
  - IMEA/IMFA: FireWire na posição 0 e **USB 2.0 na posição 1**.
  - IMEB: só FireWire na posição 0.
- **FATO**: os chips que o firmware procura são **ISP1181** (USB 1.1), **NET2270** (USB 2.0), TSB43AA82 (FireWire) e, para SCSI, Am53CF9x, FAS2x6, 53CF9x-2 e FAS466. Mensagens: "USB chip ISP1181 … found" e "USB2 chip NET2270 … found".
- **FATO**: os drivers USB usam os mesmos registradores da placa IM (0x17FA e 0x17FE, na faixa CS0) que o driver FireWire usa.
- **FATO**: a escolha do driver depende só do ID da placa. Nesse trecho, o código não confere o modelo do scanner (ID 0x1B do 815mfp).
- **FATO**: existe o erro "60-83: IMx, wrong board version installed". Não achei quem o chama (o repositório também não, `analysis/pt-BR-raw/erros.md`).
- **FATO** (`sixth.tbl`): o mesmo 6G_1094.fir serve todas as variantes da SUC: A, B, C, D, **F**, G, H, L, M e N. L e M são as placas dos modelos com IMEA/IMFA.
- **FATO**: a mesma tabela tem linhas com os IDs 0x37, 0x38, 0x39, 0x41 e 0x42. São exatamente os IDs dos G600 GW/GV/GU/GS/GT67D no FSG/TSG/001 §3.6.4.
- **DEDUÇÃO**: então o firmware também serve à geração G600 (placa IMGA). Como ele não tem o nome "IMGA", essa placa deve responder com um ID já conhecido, talvez o 0x501 ou o 0x502. **NÃO VERIFICADO.**
- **DEDUÇÃO**: o ID 0x401 (IMDA, SCSI + FireWire) e o 0x402 (IMDB, só FireWire) reforçam que a IMDB01 é uma IMD sem a parte SCSI (IC3 e J5 vazios).

### 3. Mesmo conector e barramento? (família Tx, SUCA…SUCH, nossa SUCF01)

- **FATO**: os diagramas de bloco da IMB (Fig. 3-11) e da IMD (Fig. 3-13) mostram a mesma ligação com a SUC: barramento de endereço/dados, DMA0, DMA1, controle e clock de 40 MHz (FSG/TSM/001).
- **FATO**: a SUCL e a SUCM (usadas com IMEA/IMFA) têm, segundo o manual, layout igual ao da SUCH (usada com IMDA no Magnum XL 54) (FSG/MTM/002 §3.4).
- **FATO**: a IMB e a IMD saem pelo mesmo procedimento: compartimento de interface, 3 parafusos e mola de EMC no conector (FSG/TSM/001 §9.9).
- **FATO**: IMB, IMD, IME, IMF, IMG e IMH usam os mesmos pontos de teste e as mesmas tensões: R34 = 5,3 V, +5V_D1 = 5,2 V (gerado na placa), +3.3V_D1 = 3,3 V ± 0,1 V, terra GND_T1. Fontes: FSG/TSM/001 §3.8.1 e §3.9.1; FSG/MTM/002 §3.6.1 e §3.7.1; FSG/TSG/001 §3.7.1 e §3.8.1.
- **DEDUÇÃO forte**: todas as SUC usam o mesmo conector J21 e o mesmo barramento para a placa IM, e as IM se encaixam no mesmo lugar.
- **NÃO VERIFICADO**: se isso vale para a SUCF01, que é exclusiva HP. O CPLD ao lado do J21 tem a etiqueta "SUC.006-1". O manual cita "SUC.003" como controlador de interface comum a todas as variantes (`analysis/pt-BR-raw/componentes.md`; FSG/TSM/001 §3.1). Pode ser só uma revisão, ou pode faltar algo no lado HP.
- **DEDUÇÃO**: na IMEA/IMFA, o USB 2.0 fica na posição 1, o mesmo canal (DMA1, IRQ 8) que a IMDB usa hoje. Mesmo que a SUCF01 não tenha o canal 0 completo, o USB tem boa chance de funcionar. O FireWire da IMFA, na posição 0, é que poderia não funcionar.

### 4. Troca de interface entre gerações: há relatos?

- **FATO**: a Contex trocou de interface no mesmo chassi e com o mesmo firmware. Cougar/Chameleon tinham USB 1.1 (+ SCSI). A linha Tx trouxe FireWire + SCSI. As Sx 25 e XL 42 passaram a FireWire + USB 2.0 (FSG/MTM/002 marca a IME/IMF como "NEW"). A G600 manteve FireWire + USB.
- **DEDUÇÃO**: a HP também trocou. Na `sixth.tbl`, o cc800ps (ID 0x18, segundo o relatório 09) fica numa linha SUCA, a plataforma das placas USB. O 815mfp e o 4200 (0x1B e 0x25) ficam na SUCF, com a IMDB FireWire. O manual de serviço HP da série cc800/815/4200 fala em cabo "USB or FireWire". Um trecho de busca do manual do cc800ps cita "USB interface bus" (só o trecho, NÃO VERIFICADO na página).
- **NÃO ENCONTRADO**: nenhum relato, em fórum ou documento, de alguém que trocou uma IMDA ou IMDB por uma IMEA, IMFA, IMGA ou IMHA. Também nenhum boletim da Contex sobre isso.

### 5. Uma placa USB poderia substituir a IMDB01? O que impediria

| Barreira | Situação | Rótulo |
|---|---|---|
| Firmware reconhece a placa | Sim para IMBA/IMBB/IMCA (USB 1.1) e IMEA/IMFA (USB 2.0). Não para IMGA/IMHA pelo nome. | FATO (código) / NÃO VERIFICADO para IMGA/IMHA |
| Trava por modelo HP | Nada no trecho de detecção. O erro 60-83 existe, mas não se sabe quando dispara. | FATO parcial / NÃO VERIFICADO |
| Conector e barramento | Iguais entre as SUC da Contex. Na SUCF01 HP, falta confirmar. | DEDUÇÃO forte / NÃO VERIFICADO |
| Alimentação | Mesmas tensões em todas as IM. O J2 (2×2) da IMDB recebe 3,3 V da fonte. Falta conferir se a IMEA/IMFA tem o mesmo J2 na mesma posição. No Sx 25 o 3,3 V vem da fonte (como no nosso). No XL 42 ele vem da placa LMF. | FATO (manuais) / NÃO VERIFICADO (J2) |
| Nosso 3,3 V em 2,9 V | Atinge qualquer placa IM, que pede 3,3 ± 0,1 V. Trocar a placa não resolve isso. | FATO (manual) |
| Mecânica | Mesmo compartimento. A tampa HP pode não ter abertura para o conector USB-B. | NÃO VERIFICADO |
| PC e software | O Scanner Maintenance local tem rotinas para USB e para 1394. Falta saber se o WIDEsystem/Nextimage aceita o ID HP pelo USB. | FATO (strings) / NÃO VERIFICADO |
| Velocidade | USB 1.1 (12 Mbit/s) é bem mais lento que o FireWire 400. Só o USB 2.0 (IMEA/IMFA) compensa. | DEDUÇÃO |
| Conseguir a placa | Nenhuma IMEA/IMFA à venda foi achada. Caminho realista: sucata de Sx 25, XL 42 ou Vidar Atlas/Select SP25/P42. | FATO (buscas sem resultado) |

## O que isso muda para a CAMP

1. **Ler o console J12 primeiro** (já planejado). A linha `IMDB board with IEEE1394 present` confirma que o barramento J21 está bom. Com uma placa USB no lugar, o mesmo console diria `IMFA board with IEEE1394 and USB 2.0 present` e `USB2 chip NET2270 … found`. Esse é o teste de aceitação, antes de qualquer PC.
2. **Procurar doadora no Brasil**: Contex Cougar/Chameleon **Sx 25**, Chroma/Crystal **XL 42**, ou Vidar **Atlas/Select SP25** ou **P42**. Usar esses nomes e os códigos GQ67D, GR67D, GN67D e GP67D no Mercado Livre e na OLX. Pedir foto da placa de interface com a etiqueta IMEA ou IMFA. Evitar IMBA/IMBB (lentas) e IMGA/IMHA (outra geração, risco maior).
3. **Antes de comprar**, fotografar da nossa IMDB01: o conector que vai ao J21 (contar os pinos) e o J2. Comparar com a foto da placa doadora. Se o J2 e o conector baterem, o risco elétrico é baixo.
4. **Não ligar a placa nova com o 3,3 V em 2,9 V.** Primeiro corrigir a fonte (solução barata / ATX), ou o teste não prova nada.
5. **Hawk-Eye G36 (HC68A)**: pelo guia da Contex, esse modelo tem USB e FireWire. Conferir se a nossa unidade tem a porta USB montada. Se tiver, ele já roda sem FireWire.
6. Atualizar `docs/pt-BR/sem-firewire.md`, caminho 3: antes de projetar uma placa própria, existe uma placa pronta da mesma família (IMEA/IMFA) que o firmware já aceita. Isso troca meses de engenharia por uma placa usada.

## Fontes

- Firmware HP 6G_1094 (arquivo do fabricante, só análise local, não publicado). Rotinas em HEX 0x54BBC, 0x5503C e 0x54F30; mensagens de chips; `sixth.tbl`.
- Repositório: `analysis/links/03-firewire-imdb-sbp2.md` (0x17FC = ID 0x402; slots e IRQs); `analysis/pt-BR-raw/modulos.md`, `portas.md`, `erros.md`, `componentes.md`; `research/equivalentes-erros/09-ingles-rebrands.md`; `docs/pt-BR/sem-firewire.md`; `design/psu-v2/07-connectors-harness-mechanical.md` (J2 da IMDB).
- Contex FSG/TSM/001 rev. 2.4 (inclui FSG/MTM/001, FSG/MTM/002 e SOG/PLS/013), cópia local `/home/claude/txt/cougar.txt` (PDF em `/mnt/user-data/uploads/6f9300da-cougar_36.pdf`). Cópia pública: https://www.scribd.com/document/252620203/FSG-TSM-001-2-4
- Contex FSG/TSG/001 (G600 / Toucan G25), cópia local `/home/claude/txt/fsg.txt` (PDF `/mnt/user-data/uploads/c592fb76-FSGTSG11.3.pdf`).
- Lista de peças descontinuadas: https://www.contexparts.com/discontinued-model/
- IMHA na página do HD2530: https://www.wholesalescanners.com/Contex_HD2530.html
- Nomes Contex/Vidar e códigos: https://contex.com/support/xl-tx-series/ e https://contex.com/support/g600-series/
- Guia de operação da 6ª geração (HC68A e G600, "FireWire and USB"): https://contex.com/wp-content/uploads/2018/06/Opguide_WFS_600-Ge-28feb_2007.pdf
- Manual de serviço HP cc800/815/4200 (cabo "USB or FireWire"; P/N da placa de interface): https://www.scribd.com/document/518970983/cc800-815-4200-series
- Placa HP Q1278-60015 (IMDB, esgotada na LPS): https://www.lpscomputer.com/collections/designjet-815mfp-800-copier-5500mfp-4200-scanner-parts
