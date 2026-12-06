# 08 - Peças, fontes e doadores no Brasil (busca de 05/12/2026)

Rótulos: **FATO** = li na página (link ao lado). **DEDUÇÃO** = raciocínio meu. **NÃO VERIFICADO** = só vi o trecho do buscador; não abri a página.
Ninguém foi contatado. Nada foi comprado. Preços sem frete, vistos em 05/12/2026 à noite.

## Resumo

- Só achei **um** item útil à venda no Brasil: a fonte original do scanner (HP Q1278-60072, ou seja, a PPQ-1003 da HP) na **Printertec**, por **R$ 2.055,90**, com botão de compra ativo. A loja tem DDD 31 (Minas Gerais).
- Na mesma loja, todas as outras peças do 815mfp/4200 estão **esgotadas**: placa principal, as duas placas de câmera, lente, motor da câmera, correia, monitor, folha de calibração e padrões ópticos.
- Não achei placa de interface (IMDB01), scanner Contex/HP/Vidar usado que sirva de doador, nem PPQ-1003D avulsa em OLX, Enjoei ou Amazon.com.br. O Mercado Livre bloqueia leitura automática com captcha. Por isso, os anúncios de lá abaixo são só trechos do buscador.
- Fontes equivalentes (QP-150-3B, RQ-125D, RT-125D) existem no Brasil. O estudo de preços já está em `research/psu/09-replacement-options-brazil.md`. Aqui só acrescento o que aparece no Mercado Livre.
- Contatos que valem uma ligação do Rafael: Printertec (fonte e avisos de reposição) e AKAD (importadora da Contex no Brasil, em São Paulo).

## Achados

### 1. Fonte do scanner (PPQ-1003 / PPQ-1003D)

| Anúncio | Preço | Cidade | Situação | Link |
|---|---|---|---|---|
| FONTE HP DSJ 815 MFP / 820 MFP / 4200 SCANNER (Printertec, cód. loja 17573) | R$ 2.055,90 | DDD (31) 3524-6667 = MG; cidade não aparece no site | botões "Comprar" e "Calcular frete" ativos, sem aviso de esgotado | https://www.printertec.com.br/fonte-hp-dsj-815-mfp---820-mfp---4200-scanner |

- **FATO**: a página lista os códigos Q1261-60001, Q1277-60090, Q1278-60072 e **"PPQ-1003N-R1"**. Também diz que serve no 5500MFP, no 815MFP, no CC800PS e no Scanner 4200. A descrição copia o texto da HP: "Includes power switch, connecting cable, and installation tool kit". A página **não diz** se a peça é nova, usada ou recondicionada.
- **FATO**: um vendedor estrangeiro de peças navais chama uma placa "Mean Well PPQ-1003-R4" de Q1277-60090. Isso liga esse código HP à mesma família PPQ. Fonte: https://www.snshipspare.svship.com/productDesc.php?pid=14042
- **DEDUÇÃO**: "PPQ-1003N" não aparece no datasheet da Mean Well, que só tem as letras A, B, C e D. Pode ser uma versão feita para a HP ou um erro de digitação. Antes de comprar, é preciso confirmar com a loja que a fonte tem as quatro saídas 3,3 / 5 / 12 / **24 V**, igual à nossa PPQ-1003D. Também é preciso saber se ela é nova ou usada.
- **NÃO VERIFICADO**: nenhum anúncio de PPQ-1003/PPQ-1003D no Mercado Livre. A busca do site cai no captcha e o buscador só mostra itens sem relação. OLX ("fonte mean well"): só 7 anúncios de modelos de saída única, como NES-25-24 e SP-320-24. Nenhum serve. Enjoei: nada relevante. Amazon.com.br: a busca "mean well PPQ-1003" volta vazia.
- **FATO**: a LRI / Mean Well Brasil não devolve PPQ na busca da loja: https://www.lri.com.br/loja/busca.php?loja=550282&palavra_busca=ppq

### 2. Peças do HP 815mfp / Scanner 4200 (Printertec)

Categoria da loja: https://www.printertec.com.br/pecas-para-plotters/hp-plotter/designjet-scanner-4200-c-2014 e https://www.printertec.com.br/pecas-para-plotters/hp-plotter/designjet-800815

| Peça | Código HP (da página) | Situação (FATO) | Link |
|---|---|---|---|
| CPU HP DSJ 815MFP / 4200 (placa principal) | Q1278-60002 | esgotado | .../designjet-800815/cpu-hp-dsj-815mfp---4200 |
| Camera board (dois por scanner) | Q1278-60068 / Q1261-60013 | esgotado (os dois anúncios) | .../camera-board-hp-dsj-800---q1278-60068 e ...---q1261-60013 |
| Lente da câmera | Q1261-60034 (a loja diz que a HP não vende mais) | esgotado | .../lente-hp-dsj-815---4200-da-camera |
| Motor da câmera | Q1261-60052 / Q1261-60019 | esgotado | https://www.printertec.com.br/motor-da-camera-hp-designjet-scanner-4200-p-8894 |
| Correia do scanner | Q1261-60029 | indisponível | .../designjet-scanner-4200-c-2014/correia-hp-dsj-815-mfp---4200---5500-mfp-scanner-drive-belt |
| Monitor touch screen | Q1278-69066 / Q1278-60008 | indisponível | .../touch-screen-monitor-hp-dsj-scanner-4200 |
| Folha de calibração | Q1278-60014 | esgotado | .../folha-de-calibracao-hp-dsj-815 |
| Padrão óptico (calibração das câmeras) | Q1278-60013 / Q1261-60038 | esgotado | .../optical-patern-hp-dsj-815---q1261-60038 |
| Service patterns | Q1278-60012 / Q1261-60037 | esgotado | .../acessori-tool-hp-dsj-815---q1261-60037 |

(Os links que começam com "..." ficam em https://www.printertec.com.br/pecas-para-plotters/hp-plotter/)

- **FATO**: não há placa de interface (FireWire, IMDB01) nem a peça HP Q1278-60015 nessa loja. A busca na web por esse código, em qualquer loja do Brasil, não deu nada.
- **FATO**: a razão social no rodapé é "Printertec Comércio de Produtos de Informática Ltda".
- **NÃO VERIFICADO** (Mercado Livre, só o trecho do buscador): "Scanner Lâmpada Cis Hp T2300 T2500 T3500 815mfp T1200 (Usado)", https://www.mercadolivre.com.br/scanner-lampada-cis-hp-t2300-t2500-t3500-815mfp-t1200/up/MLBU3188366809. **DEDUÇÃO**: o 815mfp usa câmeras CCD, não CIS. É quase certo que essa peça não serve.
- **NÃO VERIFICADO**: "Painel Para Dsj 500 / 800 / 815 / 4200 *Usado*". É o painel da impressora, não do scanner. Não ajuda.

### 3. Scanners usados que poderiam ser doadores

| Anúncio | Preço | Cidade | Serve de doador? | Link |
|---|---|---|---|---|
| "scanner grande formato" (OLX, usado, bom estado, publicado em 02/12) | R$ 1.250 (R$ 1.212 no Pix) | Perdizes, São Paulo - SP | **desconhecido**: o texto não diz marca nem modelo; não consegui ver as fotos | https://sp.olx.com.br/sao-paulo-e-regiao/escritorio/itens-para-escritorio/scanner-grande-formato-1557869352 |
| "Escaner Profissional Colorido OCÉ TC4 Grandes Formatos" (OLX, publicado em 07/10) | R$ 15.000 | Consolação, São Paulo - SP | provavelmente não (ver abaixo) | https://sp.olx.com.br/sao-paulo-e-regiao/informatica/perifericos-de-computador/escaner-profissional-colorido-oce-tc4-grandes-formatos-1480439847 |

- **FATO**: o anúncio de R$ 1.250 está na categoria "Fotocopiadoras" e não tem mais nenhum dado técnico.
- **DEDUÇÃO**: pelo preço e pelo bairro (perto da sede), ele merece uma olhada nas fotos ou uma visita. Só serve como doador se for um Contex da família Tx (Chroma/Crystal/Cougar), um HP 815mfp/4200/4500 ou um Vidar/Hawk-Eye. Se for CIS (SD One, HP T-series), não serve.
- **FATO**: a Océ descreve o TC4 como scanner de "single camera and single mirror" (uma câmera e um espelho): https://products.a-b-s.com/product-catalog/oce-tc4. **DEDUÇÃO**: o GB67M usa várias câmeras CCD (CBE/CBF). Com arquitetura óptica diferente, as placas de câmera e a placa principal quase certamente não são trocáveis. Isso vale mesmo que a Océ tenha vendido outros modelos feitos pela Contex (ver `research/equivalentes-erros/09-ingles-rebrands.md`).
- **NÃO VERIFICADO**: existe no Mercado Livre uma página de busca chamada "Scanner Contex Sd 4430 Semi Novo", mas o trecho do buscador só mostra scanners automotivos. Não há prova de que exista um anúncio de SD 4430.
- **FATO** (só para registro, não é doador): a Magalu anuncia um "Scanner A0 Contex SDONE 36" **novo** por R$ 34.200 (busca em https://www.magazineluiza.com.br/busca/scanner+contex/).
- OLX sem resultado útil para: "scanner contex", "colortrac", "designjet 815", "plotter hp 815", "scanner a0" (só plotter T830), "scanner plotter" e "scanner hp designjet" (só plotters T2300).

### 4. Fontes Mean Well equivalentes (só o que é novo em relação ao relatório 09)

| Anúncio | Preço | Onde | Link | Rótulo |
|---|---|---|---|---|
| Fonte Mean Well QP-150-3B 3,3/5/12/-12 V 150 W "Original NF" | não aparece no trecho | Mercado Livre | https://www.mercadolivre.com.br/fonte-mean-well-qp1503b-33v5v12v12v-150w-original-nf/up/MLBU1749220969 | NÃO VERIFICADO |
| QP-150-3A 5/3,3/12/-5 V 146 W (Loja Oficial Mean Well no ML) | R$ 1.054 (trecho) | Mercado Livre | https://www.mercadolivre.com.br/fonte-acdc-146w-quadrupla-qp1503a-533125v-mean-well/up/MLBU4125921128 | NÃO VERIFICADO; sem 24 V nem +12 V alto, então não serve sozinha |
| RQ-125D 5/12/24/-12 V 124 W | não aparece no trecho | Mercado Livre | https://www.mercadolivre.com.br/fonte-acdc-rq125d124w-quadrupla-saida-5v12v24v12v/up/MLBU1759902177 | NÃO VERIFICADO |
| RQ-125D (Amazon.com.br) | "Não disponível" | Amazon | https://www.amazon.com.br/dp/B005T7E9S8 | FATO (consulta à página de oferta) |
| RPT-60D 5/24/12 V 47,5 W, linha médica (Loja Oficial ML) | R$ 189,13 (trecho) | Mercado Livre | via https://lista.mercadolivre.com.br/loja/mean-well/ | NÃO VERIFICADO; **DEDUÇÃO**: não tem 3,3 V e as correntes são baixas, então não serve |

- QP-150-3B, QP-150-3D, RT-125D, LRS-50, EPS-65, RS-25-12 e RS-15-24 na Mean Well Brasil e na fontesmeanwell, com preços e estoque: ver `research/psu/09-replacement-options-brazil.md` (o mesmo dia; não repeti).

### 5. Quem pode ter peças ou consertar (sem contato feito)

- **AKAD**, São Paulo - SP. **FATO**: uma revista do setor diz que a AKAD é quem traz os scanners Contex ao Brasil ("Equipamento da Contex trazido pela AKAD"): https://www.revistadesktop.com.br/noticias/scanner-grande-formato-sd-onde-contex-opcao. **NÃO VERIFICADO**: o trecho do buscador de uma página antiga da AKAD falava em "Técnica e Peças", CEP 05001-000 e telefones (11) 3829-7700 / (11) 2117-2500. A página hoje dá erro 404.
- **Printertec** (MG): (31) 3524-6667, info@printertec.com.br. Fonte: dados da própria página. As peças esgotadas têm botão "Avise-me".
- **AJS / Loja do Plotter** (BH, SP, RJ): só tem a ficha do 815mfp como "modelo descontinuado", sem peça nem preço: https://www.ajs.com.br/plotter/plotter-hp-antigo/hp-designjet-815mfp.html
- As assistências de scanner de SP que achei (assistenciascanneremsp, Intercompnet, Fastscan, PHD, Maqprinter) falam de scanners de mesa ou de documentos (Fujitsu, Kodak, Avision, Canon) e de plotters. **Nenhuma cita Contex ou 815mfp.** Não as listo como fonte de peças.

## O que isso muda para a CAMP

1. **Fonte nova ou usada da Printertec (R$ 2.055,90)**: é a única PPQ achada no Brasil. Antes de comprar, o Rafael (não eu) precisa perguntar três coisas: (a) se é nova, usada ou recondicionada; (b) se tem saída de 24 V, porque o código "PPQ-1003N" é estranho; (c) qual a garantia.
   - **DEDUÇÃO**: ela só vale a pena como teste de troca direta. As hipóteses do repositório incluem limites do próprio projeto da PPQ, como a carga mínima de 2 A no 5 V e a rampa de subida. O Hawk-Eye/Vidar também tem o mesmo sintoma. Se a causa for de projeto, uma segunda PPQ vai falhar igual. Com R$ 2.055, dá para comprar a opção B (QP-150-3B + RS-15-24, cerca de R$ 1.016) ou a opção C (quatro fontes, cerca de R$ 496) do relatório 09 e ainda sobra dinheiro.
2. **Peças de câmera, placa principal, lente e calibração**: não há estoque no Brasil. Vale cadastrar o "Avise-me" da Printertec para placa principal, placa de câmera e folha de calibração (Q1278-60014). **DEDUÇÃO**: essa folha é do 815/4200 e quase certamente não resolve o HD Ultra i3650, que é de outra geração.
3. **Doador**: o único candidato barato e perto da sede é o "scanner grande formato" de R$ 1.250 em Perdizes. Primeiro passo: ver as fotos e pedir marca e modelo (feito pelo Rafael). Só segue se for Contex Tx, HP 815/4200/4500 ou Vidar.
4. **AKAD**: vale uma ligação para perguntar se tem sucata, peças ou placas da família Tx/HP 4200 encostadas, e se faz reparo de fonte. Tudo isso é NÃO VERIFICADO.
5. **Placa de interface FireWire (IMDB01)**: não existe à venda no Brasil. O caminho para o Code 10 continua sendo trocar o controlador FireWire do PC por um chip TI, não a placa do scanner.

## Fontes

- Printertec, fonte: https://www.printertec.com.br/fonte-hp-dsj-815-mfp---820-mfp---4200-scanner
- Printertec, categorias: https://www.printertec.com.br/pecas-para-plotters/hp-plotter/designjet-scanner-4200-c-2014 ; https://www.printertec.com.br/pecas-para-plotters/hp-plotter/designjet-800815
- Printertec, motor da câmera: https://www.printertec.com.br/motor-da-camera-hp-designjet-scanner-4200-p-8894
- Placa PPQ-1003-R4 = Q1277-60090: https://www.snshipspare.svship.com/productDesc.php?pid=14042
- LRI (busca PPQ): https://www.lri.com.br/loja/busca.php?loja=550282&palavra_busca=ppq
- OLX, scanner de R$ 1.250: https://sp.olx.com.br/sao-paulo-e-regiao/escritorio/itens-para-escritorio/scanner-grande-formato-1557869352
- OLX, Océ TC4: https://sp.olx.com.br/sao-paulo-e-regiao/informatica/perifericos-de-computador/escaner-profissional-colorido-oce-tc4-grandes-formatos-1480439847
- Océ TC4 (uma câmera e um espelho): https://products.a-b-s.com/product-catalog/oce-tc4
- AKAD/Contex: https://www.revistadesktop.com.br/noticias/scanner-grande-formato-sd-onde-contex-opcao
- AJS: https://www.ajs.com.br/plotter/plotter-hp-antigo/hp-designjet-815mfp.html
- Amazon RQ-125D: https://www.amazon.com.br/dp/B005T7E9S8
- Mercado Livre (só trechos do buscador; o site bloqueia leitura automática com captcha): links na seção 4 e na seção 2
- Repositório: `research/psu/09-replacement-options-brazil.md`, `research/equivalentes-erros/09-ingles-rebrands.md`
