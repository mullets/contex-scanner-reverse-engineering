# 41 — Placas IMDA/IMEA/IMFA doadoras: onde aparecem, preços e como confirmar a placa

Pesquisa de 6/dez/2026. Só leitura: ninguém foi contatado e nada foi comprado.
Base que **não** repito aqui: relatório 05 (o que é a IMDA e a trava de ID 0x401/0x402), relatório 06 (tabela de placas e IDs que o firmware aceita) e relatório 26 (leilões brasileiros de Contex).

## Resumo

1. **Nenhuma IMDA (6740D001R01) à venda foi achada no mundo.** Nem eBay, nem lojas de peças, nem leilões. O número só aparece nos manuais.
2. A **IMEA (6835A001R01)** aparece em **duas** listas de estoque (loja francesa e saldão de revenda dos EUA), **sem preço visível**. A IMFA não aparece em lugar nenhum.
3. Placa de interface Contex nova, de outras gerações, custa **US$ 780 a US$ 873** lá fora. Já um scanner Tx inteiro em leilão nos EUA sai por **US$ 25 a US$ 110**. O caminho barato é o scanner doador, não a placa avulsa.
4. **No Brasil: zero.** Nenhum Contex Tx, XL 42 ou Sx 25 em leilão, sucata ou classificado. Cuidado: "Vidar" em leilão de hospital é digitalizador de filme médico, não serve.
5. Abaixo há uma lista de modelos-doadores (códigos GE67D a GR67D), uma lista de fotos que confirmam a placa e um texto pronto para pedir isso ao vendedor.

## Achados

### A. Placas avulsas (o que existe no mercado)

| Placa | Onde apareceu | Preço | Rótulo |
|---|---|---|---|
| IMDA 6740D001R01 | Só nos manuais Contex (FSG/TSM/001) | — | **FATO**: nenhuma oferta encontrada (buscas pelo número, por "IMDA" e no eBay da Alemanha e do Reino Unido) |
| IMEA 6835A001R01 | BROKSYS STORE (França), lista "Contrôleur pour serveur", item "Contex 6835A001R01 IMEA Interface Module IEEE 1394 and USB" | não visto (só trecho de busca) | **FATO** que está listada; estoque e preço **NÃO VERIFICADOS** |
| IMEA 6835A001R01 | Saldão "MEDIA ONE BLOWOUT DEALS" (PDF de revenda dos EUA), linha 368, "IMEA INTERFACE MODULE" | sem preço no PDF | **FATO** que está na lista; data do PDF e estoque atual **NÃO VERIFICADOS** |
| IMFA 6743D001R01 | nenhum lugar | — | **FATO**: busca pelo número sem resultado |
| IMKC 6845A003R01 (só USB 2.0, geração HD) | Storagestor (EUA) | US$ 780,43 | **FATO**. **DEDUÇÃO**: não serve; "IMKC" não está na lista de IDs do firmware 6G (relatório 06) |
| IMHA 6746D001R01 | Wholesalescanners | US$ 873 | **FATO** (relatório 06). Firmware não tem o nome dela |
| "IEEE 1394 Controller Board (Fire Wire)" 0090B056R01 | contexparts.com | US$ 1.110,37 | **FATO** o preço. **DEDUÇÃO**: o prefixo 0090B é de acessório (o cabo HD50 é 0090B044R01), então deve ser a **placa FireWire do PC**, não a placa interna do scanner. Não comprar achando que é IMDA |
| Placa LMEA (lâmpada/motor, família Tx) | Hess Computers | US$ 961 | **FATO**; a loja avisa "Old Scanner, may not be available". Mostra que peça avulsa da família Tx ainda é listada, cara e incerta |

**DEDUÇÃO:** se uma IMDA nova aparecer numa loja, o preço deve ficar na faixa das irmãs (US$ 800 a US$ 1.100). Isso é mais que um scanner doador inteiro.

### B. Scanners doadores (onde a placa vem junto)

Modelos com a placa certa (**FATO**, contex.com/support/xl-tx-series e FSG/TSM/001; tabela completa no relatório 06):

| Placa | Código do modelo | Nome Contex | Nome Vidar |
|---|---|---|---|
| IMDA | GE67D / GF67D | Chroma Tx 40 / Crystal Tx 40 | Atlas 40 / Select 40 |
| IMDA | GK67D / GL67D / GM67D | Cougar / Chameleon / Premier Tx 36 | Atlas P36 / Select P36 / Select MP36 |
| IMDA | GH67D | Magnum XL 54 | Atlas P54 (NÃO VERIFICADO o nome Vidar) |
| IMEA | GN67D / GP67D | Chroma / Crystal XL 42 | Atlas P42 / Select P42 |
| IMFA | GQ67D / GR67D | Cougar / Chameleon Sx 25 | Atlas SP25 / Select SP25 |

Achados de venda:

- **FATO**: a Boggs Equipment (EUA) vendeu um **Crystal Tx 40 (GF67D)**, anúncio publicado em jan/2024, hoje "SOLD". Preço não aparece na página. https://www.boggsequipment.com/product/contex-crystal-tx-40-40-large-format-color-hd-scanner-122923000329a/
- **NÃO VERIFICADO** (só trecho de busca; o link era um redirecionamento): um **Vidar Select 40** (= Crystal Tx 40, com IMDA) num leilão on-line em Gallatin, Tennessee (EUA), a **US$ 25**, fim em 23/nov.
- **FATO** (relatório 26): em leilões públicos dos EUA, Contex, Vidar e Colortrac aparecem "para peças" com frequência; um IQ Quattro 4400 estava a US$ 110.
- **FATO**: o **Cougar Tx 36 tem código de estoque militar dos EUA (NSN)**. Peças dele aparecem em catálogos NSN (parttarget.com, aerospaceunlimited.com, "End Item: Scanner, color Cougar Tx 36"). https://www.parttarget.com/Contex-Scanning-Technology-Inc_nsn-parts.html
- **DEDUÇÃO**: se o governo americano comprou Cougar Tx 36, eles saem como sucata em leilões oficiais de excedentes (GovDeals, GSA Auctions). É o lugar mais provável de achar um Tx com IMDA.
- **FATO**: o catálogo GSA Advantage (compras do governo dos EUA) listava o Chroma Tx 40. https://www.gsaadvantage.gov/ref_text/GS25F0022P/GS25F0022P_online.htm
- **NÃO VERIFICADO**: anúncio no Mercado Libre **México** de uma peça de Chroma Tx 40 (painel 6733D001R01). Sugere que alguém na América Latina desmonta Tx 40. https://www.mercadolibre.com.mx/contex--scanner-chroma-tx-40-replacement-6733d001r01-ope-llh/up/MLMU718057770
- **FATO**: buscas de hoje no eBay da Alemanha, do Reino Unido e do Canadá não mostraram nenhum Contex Tx, XL 42 ou Sx 25 (só SD 3600 e IQ 4400 no Reino Unido).

### C. Brasil

- **FATO**: nenhum Contex Tx, XL 42, Sx 25, Vidar Atlas/Select ou HP 4200/815mfp em leilão, sucata ou classificado (buscas de hoje + relatórios 08 e 26). Os Contex que aparecem são de outras famílias (HD Ultra, SD 4490, HD 5450, Hawk-Eye G36).
- **FATO**: em leilões de hospitais brasileiros aparece "Scanner Vidar NCM" (ex.: leilão 001/2026 de uma fundação hospitalar). **DEDUÇÃO**: é digitalizador de filme de raio-X da Vidar Systems (área médica), não scanner de pranchas da família Contex. **Não serve**; descartar esses lotes.
- **DEDUÇÃO**: comprar placa ou scanner lá fora esbarra na regra da CAMP (comprar só no Brasil) e no imposto de importação. A chance real de doadora no Brasil é baixa. Os caminhos são: alerta de leilão (relatório 26), doação de escritórios de engenharia/arquitetura que tinham Contex 2003–2008, e órgãos públicos (relatório 64).

### D. Como confirmar a placa pelas fotos do vendedor

O que identifica cada placa (**FATO** pelos manuais e firmware, relatórios 05 e 06; detalhes marcados):

1. **Etiqueta do modelo do scanner**, na traseira: o código G?67D diz a placa (tabela acima). Pedir para **cobrir o número de série**.
2. **Painel traseiro do compartimento da interface**:
   - IMDA: 2 conectores FireWire 6 pinos **e** 2 conectores SCSI HD50 (entrada e passagem). **FATO** (diagrama Fig. 3-13).
   - IMEA/IMFA: FireWire **e** USB (tipo B). **DEDUÇÃO** pelo tipo de interface; posição exata NÃO VERIFICADA.
   - Só FireWire, sem SCSI nem USB = IMDB (igual à nossa) ou IMEB. Não serve como upgrade.
3. **A placa fora do scanner, frente e verso, foto nítida** (3 parafusos e a mola de EMC, manual §9.9). Procurar:
   - nome serigrafado/etiqueta "IMDA", "IMEA" ou "IMFA" e o número 6740D001R01 / 6835A001R01 / 6743D001R01;
   - na IMDA: o **IC3 montado** (chip quadrado grande de 100 pernas, provável FAS236U), o **J5 montado** (conector de 50 vias) e o diodo D2. Na nossa IMDB essas posições estão vazias;
   - na IMEA/IMFA: um chip **NET2270** (USB 2.0) além do TSB43AA82 (FireWire). **DEDUÇÃO**: o firmware procura esse chip, então ele deve estar na placa;
   - etiqueta do CPLD IC1 (a nossa diz "IMD.002-1"). Comparar ajuda a entender o ID 0x401/0x402 (relatório 05).
4. Se o scanner liga: foto da tela do painel na partida, ou (se o vendedor aceitar) o modelo que aparece no driver do PC.

**Texto pronto (Rafael manda, não o agente).** Em inglês, para eBay/leilão de fora:

> Hello. I am restoring a Contex scanner for a non-profit architecture archive in Brazil. Could you please send: (1) a photo of the model label on the back (please cover the serial number), (2) a photo of the rear connector panel, and (3) if possible, clear photos of both sides of the interface board (the small board behind the connector panel, 3 screws). I am looking for the board marked IMDA, IMEA or IMFA. Thank you.

Em português, para leiloeiro ou doador no Brasil:

> Olá. Sou de uma instituição sem fins lucrativos de arquivo de arquitetura em São Paulo. Poderia mandar: (1) foto da etiqueta de modelo na traseira (pode cobrir o número de série), (2) foto do painel de conectores de trás e (3), se possível, fotos dos dois lados da plaquinha de interface atrás desse painel (3 parafusos)? Procuro a placa marcada IMDA, IMEA ou IMFA. Obrigado.

## O que isso muda para a CAMP

1. **Não contar com uma IMDA para resolver o Code 10 agora.** Ela não está à venda em lugar nenhum, e o caminho do PC com FireWire TI (relatórios 03 e 27) continua mais barato e mais rápido.
2. **Se for buscar doadora, buscar o scanner, não a placa.** Palavras para o alerta da Superbid/BSB/João Emílio e Mercado Livre: "Chroma Tx", "Crystal Tx", "Cougar Tx", "Chameleon Tx", "Premier Tx", "Magnum XL", "Crystal XL", "Chroma XL", "Cougar Sx", "Chameleon Sx", "Vidar Atlas", "Vidar Select" e os códigos GE67D, GF67D, GH67D, GK67D, GL67D, GM67D, GN67D, GP67D, GQ67D, GR67D.
3. **Prioridade da doadora:** IMEA/IMFA (USB 2.0, aposenta o FireWire; relatório 06) > IMDA (SCSI; relatório 42 vê o custo do caminho SCSI). Uma placa só com FireWire não ajuda.
4. **Descartar lotes "Vidar NCM"** de hospitais. São de filme médico.
5. **Antes de qualquer lance ou pedido**: usar a lista de fotos da seção D. Sem a foto da placa ou do painel traseiro, não vale arriscar nem R$ 200.
6. **Se uma placa chegar**: ler o ID no console J12 antes de instalar (relatório 05, item 5) e só então testar no 815mfp. Compatibilidade com a SUCF01 continua NÃO VERIFICADA.
7. **Ideia barata (sem gasto)**: perguntar na comunidade mundial de donos (relatório 66) se alguém tem um Tx 40/Tx 36 parado para peças. O frete de uma placa pequena por correio é baixo; a regra de compra só no Brasil não impede uma **doação**. O Rafael decide.

## Fontes

- BROKSYS STORE (IMEA listada): https://broksys-store.fr/143-controleur_pour_serveur?order=product.name.asc&productListView=list&resultsPerPage=24&page=3
- MEDIA ONE BLOWOUT DEALS (PDF, linha 368 IMEA): https://790111.app.netsuite.com/core/media/media.nl?id=22826&c=790111&h=2754d0592d2c9f517e9a&_xt=.pdf&ck=QvlDUrx5AfjfYCpi&vid=QvlDUrx5AfXfYJpb&cktime=96700
- Storagestor, peças Contex (IMKC US$ 780,43; placas SUx): https://store.turbify.net/storagestor/coscsppa.html?viewfullsite=1
- contexparts, 0090B056R01 US$ 1.110,37: https://www.contexparts.com/shop/replacement-parts/ieee-1394-controller-board-fire-wire/
- Hess Computers (LMEA US$ 961, "may not be available"): https://www.hesscomputers.com/Contex_ideal_wide_format_large_format_scanners_parts_consumables.html
- Contex, modelos XL & Tx com códigos e nomes Vidar: https://contex.com/support/xl-tx-series/
- Manual Contex FSG/TSM/001 (placas por modelo): https://www.scribd.com/document/252620203/FSG-TSM-001-2-4
- Boggs Equipment, Crystal Tx 40 vendido: https://www.boggsequipment.com/product/contex-crystal-tx-40-40-large-format-color-hd-scanner-122923000329a/
- NSN do Cougar Tx 36: https://www.parttarget.com/Contex-Scanning-Technology-Inc_nsn-parts.html · https://www.aerospaceunlimited.com/rfq/contex-scanning-technology-inc/7050015477083/6729d803r01/
- GSA Advantage (Chroma Tx 40): https://www.gsaadvantage.gov/ref_text/GS25F0022P/GS25F0022P_online.htm
- Mercado Libre México (peça de Chroma Tx 40): https://www.mercadolibre.com.mx/contex--scanner-chroma-tx-40-replacement-6733d001r01-ope-llh/up/MLMU718057770
- Buscas sem resultado: "6740D001", "6743D001", "6835A001" (web); eBay.de "Contex IMDA", "Contex Chroma", "Contex Cougar", "Contex interface board"; eBay.co.uk "Contex scanner board"; HiBid "Vidar Select 40".
- Relatórios locais: `05-scsi-imda.md`, `06-interface-usb.md`, `08-pecas-brasil.md`, `26-mercado-usados.md`.
