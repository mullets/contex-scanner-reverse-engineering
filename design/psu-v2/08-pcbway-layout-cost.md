# 08 - Fabricação e montagem na PCBWay, regras de layout, custo e importação (PSU v2)

English version: [08-pcbway-layout-cost.en.md](08-pcbway-layout-cost.en.md)

Data da pesquisa: 5 dez. 2026. Placa: cerca de 127 x 76 mm, 4 camadas, bucks síncronos de 3,3 V / 5,3 V até 10 A, buck/boost de 2-3 A para 12/24 V, supervisores/sequenciadores, fusíveis eletrônicos, headers JST VH 3,96 mm, bornes de parafuso, LEDs, pontos de teste. Quantidade 2-5 (turnkey).

Rótulos: **VERIFICADO** = lido por mim na página citada. **NÃO VERIFICADO** = visto só num trecho de resultado de busca ou num resumo de terceiros. **COTAÇÃO-ROBÔ** = número lido no formulário de cotação ao vivo da PCBWay por uma execução de automação de navegador em 5 dez. 2026 (eu não vi a página; tratar como indicativo). **ESTIMATIVA** = minha própria aritmética ou suposição.

## Resumo (pt-BR)

- A PCBWay atende a placa sem nada especial: 4 camadas, 2 oz por fora e 1 oz por dentro, ENIG, máscara verde, 1,6 mm. Em 2 oz, a trilha e o espaço mínimos são cerca de 7/8 mil (0,18/0,20 mm). Projete com folga, usando 0,25/0,25 mm.
- Cotação automática de hoje (5 PCBs, ENIG, 2 oz): placa nua US$ 152,39 em 4-5 dias. A montagem turnkey sai por US$ 148,59 para 50 itens únicos, 150 SMD e 12 PTH, com o stencil incluído. Os componentes são cobrados à parte, pelo preço de custo.
- Para o Brasil, o frete da placa nua (0,17 kg) ficou entre US$ 40 (FedEx) e US$ 60 (DHL). Com a placa montada vai ficar mais caro.
- A PCBWay não parece estar no Remessa Conforme. Então paga 60% de II sobre produto + frete, mais ICMS de 17% em SP calculado "por dentro", mais a taxa de serviço da DHL (US$ 22,50 ou 2%). Na prática, os impostos quase dobram o valor.
- Estimativa total para 5 placas montadas: cerca de US$ 1.200 entregues (US$ 611 de pedido + cerca de US$ 593 de impostos e taxas). O valor dos componentes é o que tem mais incerteza.
- Layout: laço quente mínimo, com o capacitor de entrada colado em VIN/PGND. Nó SW pequeno, plano de GND contínuo em L2, sense Kelvin e vias térmicas de 0,3 mm a cada 1,0-1,2 mm sob o QFN.
- EDA: KiCad 10.0.x com o plugin oficial da PCBWay, que exporta Gerber, BOM com MPN e arquivo de pick-and-place. Configure o DRC com as regras da PCBWay para 2 oz.

---

## 1. Capacidades da PCBWay relevantes para esta placa

### 1.1 Fabricação (linha padrão de PCB)

Fonte: PCBWay "PCB Capabilities", https://www.pcbway.com/capabilities.html (VERIFICADO, 5 dez. 2026)

| Item | Regra da PCBWay | Uso nesta placa |
|---|---|---|
| Camadas | 1-14 camadas na linha padrão | 4 camadas |
| Cobre externo | 1 a 8 oz (35-280 µm) | **2 oz** (3 oz é possível, mas aumenta muito o espaçamento mínimo, ver abaixo) |
| Cobre interno | 1 / 1,5 / 2 / 3 / 4 oz, para placas de 4-10 camadas | 1 oz, ou 2 oz para um plano interno de GND/alimentação |
| Espessura | 0,2-3,2 mm, 1,6 mm padrão; ±10 % para t ≥ 1,0 mm | 1,6 mm |
| Trilha/espaço mínimos (genérico) | 0,1 mm / 4 mil | Não usar em 2 oz (ver a tabela seguinte) |
| Furação CNC | 0,15-6,0 mm. Furos abaixo de 0,2 mm ou acima de 6 mm custam mais | Vias de 0,3 mm ou mais |
| Anel anular | no mínimo 0,15 mm (6 mil) | 0,15 mm ou mais; 0,2 mm nas vias de potência |
| Tolerância do furo acabado | PTH ±0,08 mm, NPTH ±0,05 mm | Importante para os pinos do VH e dos bornes de parafuso |
| Acabamentos | HASL (com ou sem chumbo), ouro por imersão (ENIG), OSP, ouro duro, prata por imersão, estanho por imersão, ENEPIG | **ENIG** (pads planos para QFN/passo fino) |
| Máscara de solda | verde, vermelha, amarela, azul, branca, preta, verde/preta fosca, roxa, nenhuma. Sem custo extra para verde, vermelha, amarela ou azul | Verde: a mais barata, e é a cor que a PCBWay considera mais fácil para uma ponte de máscara fina (ver a tabela avançada) |
| Painelização | V-score, fresagem com abas, fresagem com abas e furos de destaque; manter 1,6 mm entre placas na fresagem com abas | Não é necessária: com 127 x 76 mm a placa está acima do limite de painelização de 50 x 100 mm da PCBWay (seção 1.2) |
| Teste | flying probe e AOI grátis | - |

Regras com cobre mais grosso. Fonte: tabela "Advanced PCB Capabilities" da PCBWay, que aparece na mesma página (https://www.pcbway.com/capabilities.html) (VERIFICADO). Todos os valores são antes da compensação, dados como processo normal / de dificuldade média.

| Cobre | Largura/espaço mínimos externos | Largura/espaço mínimos internos | Anel anular externo, via / furo de componente |
|---|---|---|---|
| 35 µm (1 oz) | 5/6 mil normal, 5/5 médio | 4/5 mil normal | 5 / 10 mil |
| 70 µm (2 oz) | **7/8 mil normal**, 6/7 médio | 6/8 mil normal | 7 / 12 mil |
| 105 µm (3 oz) | **10/12 mil normal**, 8/10 médio | 8/11 mil normal | 8 / 14 mil |

- Em cobre de 2 oz ou mais, a ponte mínima de máscara de solda é de 5 mil (normal) ou 4 mil (médio). A abertura da máscara é de 2 mil ou mais. Mesma tabela avançada (VERIFICADO).
- **Consequência para QFN:** com cobre externo de 2 oz, um QFN de passo 0,5 mm tem um vão entre pads de cerca de 0,2-0,25 mm, perto da regra de espaço de 8 mil (0,2 mm). Escolha peças com passo de 0,5 mm ou maior. Confira que o vão entre pads do footprint é de pelo menos 0,2 mm. Se um controlador tiver passo de 0,4 mm, considere cobre externo de 1 oz com planos internos de 2 oz (ESTIMATIVA, julgamento de engenharia).
- Vias tampadas: diâmetro de tampão de 0,20-0,40 mm (preenchimento de 70 %) em placas de 0,4-2,4 mm de espessura (tabela avançada, VERIFICADO).

### 1.2 Vias térmicas nos pads (via-in-pad)

- A PCBWay descreve a via-in-pad como preenchida com resina e com tampa eletrodepositada (IPC-4761 Tipo VII). Ela diz que o processo "requires more time and effort", o que aumenta custo e prazo. Fontes: https://www.pcbway.com/pcb_prototype/PCB_Via_in_Pad.html (VERIFICADO) e https://www.pcbway.com/pcb_prototype/PCB_Via_Covering.html (VERIFICADO: cobre os Tipos I-VII; o Tipo VII é preenchido, planarizado e metalizado por cima, e a PCBWay usa resina epóxi como preenchimento).
- A página de cotação avançada lista uma opção "All vias filled with resin and capped": https://www.pcbway.com/HighQualityOrderOnline.aspx (NÃO VERIFICADO, só trecho de busca). **O acréscimo de preço não foi visto.** Peça cotação com e sem a opção.
- Num comentário de 2023 na página de via-in-pad, a equipe da PCBWay chamou vias de 0,15 mm de "very expensive" e recomendou 0,2 mm (VERIFICADO, conversa de comentários na mesma página).
- **Recomendação para 2-5 placas:** usar vias térmicas abertas simples de 0,3 mm no pad exposto. Reduzir a pasta no EP para cerca de 50-60 % com abertura em janelas, para limitar o escoamento da solda. Isso evita o acréscimo de preenchimento e tampa. Pagar por vias preenchidas e tampadas só se o datasheet do conversor exigir (ESTIMATIVA / julgamento de projeto).

### 1.3 Montagem (PCBA)

Fontes: https://www.pcbway.com/assembly-capabilities.html (VERIFICADO), https://www.pcbway.com/assembly-faq.html (VERIFICADO), https://www.pcbway.com/pcb-assembly.html (VERIFICADO)

- **Opções de compra de peças:** consignado/kit, turnkey, ou turnkey parcial (combo). No turnkey, a PCBWay diz que não acrescenta margem sobre as peças e pede aprovação antes de qualquer decisão ou substituição (assembly-capabilities, VERIFICADO). Ela cita distribuidores autorizados, entre eles Digi-Key, Mouser, Arrow e Avnet (pcb-assembly.html, VERIFICADO).
- **Processo:** SMT, PTH e misto, em um ou nos dois lados. Solda com ou sem chumbo. Stencil de aço inox cortado a laser (VERIFICADO).
- **Pedido mínimo:** "as low as 5 pieces" (VERIFICADO). O painel de pedidos ao vivo no pcb-assembly.html também mostra pedidos de 1-2 peças, então pedir só 2 placas pode ser possível. Pergunte ao representante de vendas (VERIFICADO que o painel os mostra).
- **Passo fino e BGA:** passivos 01005, BGA com passo de 0,3 mm com raio X, passo fino de 0,25 mm (VERIFICADO).
- **Tamanho da placa:** mínimo 10 x 10 mm, máximo 250 x 500 mm. Placas menores que 50 x 100 mm, ou não retangulares, precisam ser painelizadas (VERIFICADO; o FAQ diz 50 x 100 mm). Esta placa tem 127 x 76 mm, então não precisa de painel.
- **Bordas destacáveis:** necessárias se o cobre chegar a menos de 3,5 mm da borda da placa (FAQ Q14, VERIFICADO). Ou mantenha 3,5 mm de afastamento nas duas bordas longas, ou deixe a PCBWay acrescentar as bordas.
- **Inspeção:** visual, AOI, raio X "for BGAs, QFN", ICT, e teste funcional seguindo o seu próprio procedimento (VERIFICADO). A página de teste funcional diz que o AOI é grátis, enquanto raio X e teste funcional custam a mais: https://www.pcbway.com/pcb_prototype/PCB_Assembly_Functional_Testing.html (VERIFICADO). **Peça raio X nos QFNs de 10 A**, para conferir vazios nos pads expostos.
- **PTH:** oferecido; a página dedicada é https://www.pcbway.com/pcb_prototype/Through_Hole_Assembly.html (não lida). Os headers JST VH e os bornes de parafuso serão PTH e contados como "thru-holes" na cotação (assembly-capabilities, VERIFICADO).
- **Verniz de proteção (conformal coating):** uma pergunta e resposta da PCBWay diz que o verniz está disponível após a montagem, se combinado com o representante: https://www.pcbway.com/project/question/Does_PCBWay_provide_conformal_coating_as_an_option_to_assembly_service.html (NÃO VERIFICADO, trecho). Nenhum preço visto.
- **Normas:** IPC-A-610 Classe 2 (FAQ, VERIFICADO); a página inicial de PCBA também menciona Classe 3.
- **O prazo** só começa quando todas as peças e arquivos estão completos (VERIFICADO). Em pedidos turnkey, depende da compra das peças; as PCBs e o stencil são feitos enquanto as peças chegam (FAQ Q17, VERIFICADO).
- **Peças que sobram:** não são devolvidas, a menos que você peça (FAQ Q6, VERIFICADO). Peça que as sobras sejam enviadas de volta. Note que elas aumentam o valor aduaneiro.

### 1.4 Arquivos exigidos

Fonte: https://www.pcbway.com/assembly-file-requirements.html (VERIFICADO)

- **Gerber RS-274X**, o mesmo conjunto da fabricação. No mínimo, a montagem precisa das camadas de cobre, serigrafia e pasta de solda.
- **BOM** em .xls, .xlsx ou .csv. No turnkey, inclua: nº da linha, quantidade, designadores de referência, part number, descrição, encapsulamento, tipo (SMT/PTH/híbrido), **nome do fabricante, part number do fabricante, part number do distribuidor**. Há um exemplo de BOM com link na página.
- **Centroide / pick-and-place:** referência, X, Y, rotação, lado. Só peças SMT. Há um arquivo de exemplo com link na página.
- Também recomendados: desenhos de montagem, instruções especiais, fotos.
- Furação: a página de fabricação pede Gerber (ou .pcb/.pcbdoc). Arquivos de furação Excellon são parte padrão de um pacote Gerber (não lido explicitamente numa página da PCBWay).

### 1.5 Plugin do KiCad e exportação

- Plugin oficial: https://github.com/pcbway/PCBWay-Plug-in-for-Kicad (VERIFICADO, última versão v1.0.5, 31 mar. 2026). Ele exporta Gerbers, uma netlist IPC, uma BOM e um arquivo de pick-and-place, e envia tudo para a PCBWay. O README diz que o plugin foi atualizado para o KiCad 10 e pode fazer pedidos de montagem. O pedido de montagem precisa de um campo "Manufacture Part Number", então rode antes o "Update Board from Schematic". Campos da BOM que ele exige: designador, quantidade, MPN, encapsulamento/footprint. Fabricante e descrição são opcionais.
- Instale pelo Plugin and Content Manager do KiCad, ou como ZIP via "Install from File" (mesma página, VERIFICADO).
- Procedimento manual do arquivo de posições no KiCad (definir a origem de furação/posicionamento, depois File > Fabrication Outputs > Footprint Position File): https://www.pcbway.com/helpcenter/design_instruction/Generate_Position_File_in_Kicad.html (NÃO VERIFICADO, trecho).

### 1.6 Arquivos de regras de projeto

- Não encontrei nenhum arquivo `.kicad_dru` oficial da PCBWay nesta busca. Digite as regras à mão: ver a tabela da seção 4.2, tirada das tabelas de capacidade acima.

---

## 2. Custo e prazo (5 placas)

### 2.1 PCB nua, pelo formulário de cotação da PCBWay

Fonte: https://www.pcbway.com/orderonline.aspx. COTAÇÃO-ROBÔ, 5 dez. 2026. Configuração: 127 x 76 mm, qtd 5, 4 camadas, FR-4 TG150, 1,6 mm, interno 1 oz, máscara verde, serigrafia branca.

| Variante | Preço (USD) | Prazo de fabricação |
|---|---|---|
| ENIG, 2 oz externo | **152,39** | 4-5 dias |
| idem, mais rápido | 203,77 / 252,78 / 465,78 | 72 h / 48 h / 24 h |
| HASL sem chumbo, 2 oz externo | 173,53 | 4-5 dias |
| ENIG, 1 oz externo | 79,83 | 4-5 dias |

- O HASL saiu mais caro que o ENIG. Isso é incomum e pode refletir uma promoção ou um erro do robô, então confira de novo manualmente.
- Passar de 1 oz para 2 oz de cobre externo mais ou menos dobra o preço da placa nua (COTAÇÃO-ROBÔ).
- Para comparação, a página de preços da PCBWay mostra uma placa de 4 camadas, 170 x 50 mm, 1 oz HASL a "$173 → $115 / 10 pcs": https://www.pcbway.com/prototype_pcb/Price-of-PCB-Prototype.html (VERIFICADO, exemplo de cliente).

### 2.2 Montagem

- **COTAÇÃO-ROBÔ** em https://www.pcbway.com/quotesmt.aspx, 5 dez. 2026: turnkey, 5 placas, lado de cima, 50 peças únicas, 150 SMD, 0 BGA, 12 peças PTH. Resultado: **US$ 148,59 (US$ 29,70/placa)**, 2-4 dias úteis. Não apareceu linha separada de stencil, setup ou DTP. Verniz, raio X e FCT não tinham preço listado, então peça pelo representante.
- A página inicial da PCBWay anuncia "PCBA $29 / 20 pcs" e "PCBA provides free stencil" (https://www.pcbway.com/pcb-assembly.html, VERIFICADO). O FAQ diz que a cotação online cobre ferramental, stencil e mão de obra, e as peças são acrescentadas no turnkey (FAQ Q10, VERIFICADO).
- **Componentes (ESTIMATIVA):** cerca de US$ 40-70 por placa para esta BOM (CIs buck de 10 A ou controladores com MOSFETs, indutores blindados, bancos de MLCC, fusíveis eletrônicos, supervisores, JST VH, bornes). Isso dá **cerca de US$ 250 para 5 placas, incluindo sobras**. Esta é a maior incerteza; troque-a pela cotação de BOM da PCBWay, que eles dizem fornecer em 24 h (pcb-assembly.html, VERIFICADO).

### 2.3 Frete para o Brasil

- COTAÇÃO-ROBÔ, PCB nua com 0,17 kg: **FedEx-FICP US$ 40,32 (4-6 dias), FedEx-IP US$ 51,09 (4-6 dias), DHL US$ 60,31 (3-6 dias)**. O robô não listou opção de correio registrado ou postal.
- Com placas montadas e peças de sobra devolvidas, espere cerca de 0,4-0,7 kg e cerca de **US$ 55-80** (ESTIMATIVA).

### 2.4 Importação no Brasil (dezembro de 2026)

- **Regime:** remessas expressas (courier) com valor aduaneiro de até US$ 3.000 passam pelo **Regime de Tributação Simplificada (RTS)**, com **60 % de Imposto de Importação (II) sobre o valor aduaneiro (mercadoria + frete + seguro)**. Fonte: https://www.gov.br/receitafederal/pt-br/assuntos/aduana-e-comercio-exterior/manuais/remessas-postal-e-expressa/topicos/tributacao (NÃO VERIFICADO, trecho).
- **Remessa Conforme (PRC):** a página da Receita Federal (atualizada em 14 set. 2026) dá estas alíquotas (VERIFICADO):
  - sites certificados: II de 0 % até US$ 50; acima de US$ 50, 60 % menos US$ 30;
  - **sites não certificados: 60 % sem desconto.**
  - Fonte: https://www.gov.br/receitafederal/pt-br/assuntos/aduana-e-comercio-exterior/manuais/remessas-postal-e-expressa/preciso-pagar-impostos-nas-compras-internacionais/quanto-pagarei-de-imposto
- A Serasa relata que a "taxa das blusinhas" de 20 % (a antiga alíquota até US$ 50) foi zerada em maio de 2026 pela MP 1.357/2026: https://www.serasa.com.br/blog/remessa-conforme/ (NÃO VERIFICADO, trecho). Isso não importa aqui, porque o pedido está muito acima de US$ 50.
- **Suponha que a PCBWay NÃO é certificada no PRC.** Não conferi a lista da RFB. Confira em https://www.gov.br/receitafederal/pt-br/assuntos/aduana-e-comercio-exterior/manuais/remessas-postal-e-expressa/empresas-certificadas-no-programa-remessa-conforme-prc. Se fosse certificada, a economia seria de só US$ 30.
- **ICMS:** cobrado "por dentro": base = (mercadoria + frete + seguro + II) / (1 − alíquota). A alíquota é de 17-20 % conforme o estado (mesma página da RFB, VERIFICADO). A tabela do Comsefaz lista **SP = 17 %**: https://comsefaz.org.br/novo/wp-content/uploads/2025/01/Aliquota-ICMS-import.-RTS-por-UF-17_-e-20_.pdf (NÃO VERIFICADO, trecho). Dez estados passaram para 20 % em abril de 2025; SP não estava entre eles: https://agenciabrasil.ebc.com.br/economia/noticia/2025-03/aliquota-do-icms-sobre-compras-internacionais-sobe-de-17-para-20 (VERIFICADO no texto do trecho; artigo lido pelo resultado de busca).
- **Como o courier cobra:** a DHL paga os impostos na chegada e cobra o destinatário por uma Nota de Débito antes da entrega. Taxas da DHL (VERIFICADO, artigo de 27 nov. 2026, https://www.dhl.com/discover/pt-br/taxes-and-customs/importacao-via-courier-rts):
  - serviço administrativo: US$ 22,50 ou 2 % de (II + ICMS), o que for maior;
  - taxa de liberação do courier: cerca de US$ 4;
  - armazenagem: US$ 0,40/kg/dia se a carga ficar retida;
  - inspeção física: US$ 10.
  - As taxas da FedEx não foram conferidas.

### 2.5 Estimativa do custo entregue (ESTIMATIVA, USD, SP, DHL)

| Linha | USD |
|---|---|
| PCB 4 camadas 2 oz ENIG (COTAÇÃO-ROBÔ) | 152,39 |
| Mão de obra de montagem + stencil (COTAÇÃO-ROBÔ) | 148,59 |
| Componentes (ESTIMATIVA) | 250,00 |
| Frete (ESTIMATIVA, montada) | 60,00 |
| **Valor aduaneiro** | **610,98** |
| II 60 % (fora do PRC) | 366,59 |
| ICMS 17 % por dentro | 200,22 |
| Taxa administrativa DHL (22,50) + liberação (~4) | 26,50 |
| **Total entregue** | **≈ 1.204** |

- Impostos e taxas somam cerca de 97 % do valor aduaneiro. Converta para BRL pela taxa de câmbio do dia em que a declaração for registrada (página da RFB).
- Prazo para planejamento: cerca de 1-2 dias de revisão dos arquivos, mais 4-5 dias de fabricação da PCB em paralelo com a compra das peças (cerca de 3-10 dias no turnkey), mais 2-4 dias de montagem, 3-6 dias em trânsito e 2-7 dias na alfândega. Isso dá **cerca de 3-4 semanas** (ESTIMATIVA).
- **Alavancas de custo:**
  - Usar 1 oz externo com planos internos de 2 oz, se o orçamento térmico e de corrente permitir. Isso economizou cerca de US$ 72 na placa nua, antes do multiplicador de 60 % + ICMS.
  - Deixar os conectores PTH sem montar e soldá-los localmente, para que o valor deles não seja tributado.
  - Pedir 5 placas em vez de 2, já que o custo de setup é quase todo fixo.

---

## 3. Lista de conferência de layout para os bucks de corrente alta (baseada em TI / ADI)

Fontes:
- ADI AN-136, "PCB Layout Considerations for Non-Isolated Switching Power Supplies" (H. Zhang): https://www.analog.com/en/resources/app-notes/an-136.html (VERIFICADO por extrato completo de busca, incluindo a lista de conferência da Tabela 1)
- TI SLYT614, "Five steps to a great PCB layout for a step-down converter" (C. Glaser): https://www.ti.com/lit/pdf/slyt614 (NÃO VERIFICADO, lista de conclusões vista em extrato)
- TI SLVA963, "Reduced Size, Double-Sided Layout for High-Current DC/DC Converters": https://www.ti.com/lit/pdf/slva963 (NÃO VERIFICADO, trecho)
- TI SLMA002, nota de aplicação PowerPAD: https://www.ti.com/lit/pdf/slma002 (NÃO VERIFICADO, trecho: vias térmicas de 0,3 mm)

**Empilhamento (4 camadas):** L1 componentes de potência e roteamento de potência (2 oz) / L2 GND sólido / L3 preenchimentos de VIN/VOUT e sinais lentos / L4 GND e sinais (2 oz). Uma camada de terra entre as camadas de potência e de sinais pequenos é o item 1.3 da AN-136 (VERIFICADO).

| # | Conferência | Fonte |
|---|---|---|
| 1 | Posicione primeiro o capacitor cerâmico de entrada, colado em VIN/PGND. Minimize o laço CIN → FET do lado alto → FET do lado baixo → PGND (o "laço quente"). A TI diz "every millimeter makes a difference". Use 0,1-10 µF X5R/X7R; evite Y5V. | AN-136 (VERIFICADO); SLVA963 (NÃO VERIFICADO) |
| 2 | Mantenha os componentes do laço quente num só lado e as trilhas de potência numa só camada. Se uma troca de camada for inevitável, faça-a num caminho de corrente contínua (saída do indutor), com várias vias. | AN-136 2.4 (VERIFICADO) |
| 3 | Mantenha o cobre do nó SW só do tamanho que a corrente exige. Blinde-o com GND e mantenha-o longe de FB/sense. | AN-136 2.5 (VERIFICADO) |
| 4 | Ordem de trabalho: capacitor de entrada → indutor e SW (com snubber, se houver) → capacitor de saída e VOS → peças de sinal pequeno → terra em ponto único. | SLYT614 (NÃO VERIFICADO) |
| 5 | Dê a cada conversor seu próprio capacitor de entrada local e um caminho de corrente de entrada separado, para evitar acoplamento por impedância comum entre fontes não sincronizadas. Relevante aqui: 3,3 V, 5,3 V e 12/24 V compartilham a entrada. | AN-136 2.7 (VERIFICADO) |
| 6 | Coloque a ilha analógica/SGND sob o controlador, com uma única ligação SGND-PGND, de preferência no pad exposto. | AN-136 3.2-3.4 (VERIFICADO) |
| 7 | Sense de corrente Kelvin: roteie SENSE+/− como um par justo a partir dos pads do shunt, com o capacitor de filtro nos pinos do CI, longe de SW/TG/BG/BOOST. Use a mesma regra para os shunts ILIM/IMON dos fusíveis eletrônicos. | AN-136 3.6 (VERIFICADO) |
| 8 | Roteie FB/VOS a partir do capacitor de saída (ou do ponto de carga) como um par. Mantenha o divisor de FB ao lado do pino FB. | AN-136 3.7 (VERIFICADO) |
| 9 | Roteie o par de acionamento de portão TG/SW com área de laço mínima, numa só camada. Para controladores: trilhas INTVCC, PGND, TG, BG, SW e BOOST com pelo menos 20 mil de largura. | AN-136 3.8, 3.10 (VERIFICADO) |
| 10 | Vias térmicas do pad exposto: furo de 0,3 mm com passo de 1,0-1,2 mm. Para um QFN de 10 A com EP de cerca de 3 x 3 mm, isso dá uma grade 3 x 3 (9 vias); para um EP maior, 12-16 vias. Ligue-as ao plano GND de L2 e a um preenchimento de cobre em L4. Faça a pasta do EP em janelas. | SLMA002 (NÃO VERIFICADO); passo de LFCSP da ADI resumido em https://www.ic-components.com/blog/Thermal-Vias-in-PCBs-Design-Guidelines,Thermal-Performance,and-Soldering-Considerations.jsp (NÃO VERIFICADO); a quantidade de vias é uma ESTIMATIVA |
| 11 | Use grandes preenchimentos de VIN/VOUT/GND em vez de trilhas. Use várias vias em toda troca de camada que leve potência: cerca de 1 A por via de 0,3 mm é uma regra prática comum (ESTIMATIVA), então planeje pelo menos 10-12 vias por transição de 10 A. | AN-136 2.2-2.3 (VERIFICADO); capacidade da via ESTIMATIVA |
| 12 | Posicione os capacitores de saída perto da carga ou do conector. Mantenha o cobre de VOUT do indutor até os capacitores curto e largo. | AN-136 1.1 (VERIFICADO) |
| 13 | Afaste as fontes de calor entre si (os dois estágios de 10 A). Não as empilhe uma sobre a outra em lados opostos. Mantenha resistores de sense e eletrolíticos fora do calor delas. | julgamento (ESTIMATIVA) |

**Largura de cobre por ampère (ESTIMATIVA, ajuste da curva externa/interna da IPC-2221, calculado por mim).** A IPC-2152 em geral permite trilhas externas mais estreitas que a IPC-2221, então estes valores são conservadores. Calculadora da PCBWay: https://www.pcbway.com/pcb_prototype/trace-width-calculator.html (não lida).

| Corrente | 2 oz externo, ΔT 10 °C | 2 oz externo, ΔT 20 °C | 1 oz interno, ΔT 20 °C |
|---|---|---|---|
| 3 A | 0,7 mm | 0,45 mm | 2,3 mm |
| 5 A | 1,4 mm | 0,9 mm | 4,7 mm |
| 10 A | **3,6 mm** | **2,4 mm** | 12,3 mm |

- Regra para esta placa: levar 10 A em preenchimentos externos de 2 oz com pelo menos 4 mm de largura, ou num preenchimento mais um preenchimento interno espelhado. Não roteie 10 A só em cobre interno de 1 oz.
- Nos headers JST VH, a especificação por pino do próprio conector limita a corrente antes do cobre. Confira a especificação do conector contra o projeto do chicote (arquivo 07).

---

## 4. Fluxo de EDA e revisão antes do pedido

### 4.1 Ferramentas

- **KiCad 10.0.x.** A 10.0.0 foi lançada em março de 2026 (https://www.kicad.org/blog/2026/03/Version-10.0.0-Released/, NÃO VERIFICADO, trecho). A 10.0.8 aparece em outubro de 2026 (https://www.kicad.org/blog/2026/10/KiCad-10.0.8-Release/, NÃO VERIFICADO, trecho). Use a versão 10.0.x mais recente.
- Bibliotecas: símbolos e footprints padrão do KiCad para passivos, JST VH (`Connector_JST:JST_VH_*`) e bornes. Para CIs conversores, fusíveis eletrônicos e indutores, use modelos dos fabricantes: downloads "CAD/footprint" da TI e da ADI (Ultra Librarian), SnapEDA ou Component Search Engine. **Confira todo footprint baixado contra o padrão de pads do datasheet**, em especial o tamanho do EP, as janelas de pasta e o pino 1 (ESTIMATIVA / prática).
- Acrescente os campos `MPN`, `Manufacturer` e `LCSC/Distributor PN` em todo símbolo. O plugin da PCBWay precisa do campo MPN (seção 1.5).
- Opcional: use o KiBot ou os jobsets da CLI do KiCad para gerar Gerber/furação/BOM/posições de forma reproduzível, junto com o plugin da PCBWay.

### 4.2 Valores de DRC sugeridos (derivados das tabelas da PCBWay, 2 oz externo / 1 oz interno)

| Regra | Valor | Base na PCBWay |
|---|---|---|
| Trilha mínima (externa) | 0,20 mm | 7 mil normal em 70 µm |
| Afastamento mínimo (externo) | 0,25 mm (0,20 mm só no fan-out do QFN) | 8 mil normal em 70 µm |
| Trilha/afastamento mínimos (interno, 1 oz) | 0,15 / 0,15 mm | 4/5 mil normal em 35 µm |
| Furo mínimo (via) | 0,30 mm | abaixo de 0,2 mm custa a mais; 0,15 mm é o mínimo |
| Anel anular mínimo | 0,18 mm (7 mil) externo em 2 oz | 7 mil em 70 µm |
| Espaçamento entre furos de vias | 0,30 mm ou mais | 11 mil ou mais para vias ≤ 0,45 mm |
| Cobre até a borda da placa | 0,5 mm (3,5 mm nas bordas longas se não houver bordas destacáveis) | 0,25 mm mínimo; 3,5 mm para SMT sem bordas destacáveis |
| Ponte de máscara de solda | 0,13 mm (5 mil) | 5 mil em ≥ 2 oz |
| Texto de serigrafia | altura ≥ 1,0 mm, traço ≥ 0,15 mm | 0,8 mm / 0,15 mm mínimo |

### 4.3 Lista de revisão antes do pedido

1. Rode o ERC do esquemático até ficar limpo. Todo símbolo tem MPN, todo MPN está em estoque, e nenhuma peça está em fim de vida (EOL). Marque as peças DNP na BOM e no arquivo de posições.
2. O DRC está limpo com as regras da seção 4.2. Nenhum item desconectado. Preenchimentos de zona atualizados.
3. Laços quentes, nós SW, sense Kelvin e roteamento de FB seguem a lista de conferência da seção 3. Peça a uma segunda pessoa que revise contra o exemplo de layout do datasheet de cada conversor.
4. Vias térmicas do EP e janelas de pasta conforme especificado. Decida entre vias abertas e vias preenchidas/tampadas (custo).
5. Os caminhos de corrente atendem à tabela de larguras. A quantidade de vias é adequada em cada troca de camada.
6. Mecânica: os tamanhos de furo do VH e dos bornes casam com os datasheets dentro da tolerância de PTH de ±0,08 mm. Furos de fixação e áreas de exclusão posicionados. O contorno da placa está em Edge.Cuts.
7. Montagem: a painelização deixou de ser problema para esta placa. As bordas longas mantêm 3,5 mm livres, ou bordas destacáveis foram pedidas. Marcas de polaridade e de pino 1 estão na serigrafia. Fiduciais (3 peças, 1 mm) acrescentados (ESTIMATIVA / prática).
8. Pontos de teste em todo trilho, PGOOD e EN, e nas linhas de falha dos fusíveis eletrônicos. Escreva uma nota curta de FCT/primeira energização para enviar à PCBWay, se comprar o teste funcional.
9. Saídas:
   - Gerber RS-274X mais Excellon, conferidos no visualizador de Gerber do KiCad;
   - BOM .xlsx com as colunas da PCBWay;
   - centroide em mm, com lado de cima/baixo;
   - desenho de montagem em PDF. Opcional: renderização 3D.
10. No formulário de cotação, confirme:
    - 4 camadas, 2/1 oz, ENIG, 1,6 mm, máscara verde;
    - raio X nos QFNs;
    - devolução das peças de sobra;
    - solda sem chumbo;
    - aprovação exigida antes de qualquer substituição.
11. Alfândega: garanta que a fatura comercial mostre o valor real. Esteja pronto para pagar II + ICMS + taxas da DHL pela Nota de Débito.

---

## Lista de fontes

- https://www.pcbway.com/capabilities.html (VERIFICADO)
- https://www.pcbway.com/assembly-capabilities.html (VERIFICADO)
- https://www.pcbway.com/assembly-file-requirements.html (VERIFICADO)
- https://www.pcbway.com/assembly-faq.html (VERIFICADO)
- https://www.pcbway.com/pcb-assembly.html (VERIFICADO)
- https://www.pcbway.com/pcb_prototype/PCB_Via_in_Pad.html (VERIFICADO)
- https://www.pcbway.com/pcb_prototype/PCB_Via_Covering.html (VERIFICADO)
- https://www.pcbway.com/pcb_prototype/PCB_Assembly_Functional_Testing.html (VERIFICADO)
- https://www.pcbway.com/prototype_pcb/Price-of-PCB-Prototype.html (VERIFICADO)
- https://www.pcbway.com/orderonline.aspx e https://www.pcbway.com/quotesmt.aspx (COTAÇÃO-ROBÔ, 5 dez. 2026)
- https://github.com/pcbway/PCBWay-Plug-in-for-Kicad (VERIFICADO)
- Receita Federal "Quanto vou pagar de impostos?" (VERIFICADO, atualizado em 14 set. 2026); RFB "Tributação" (NÃO VERIFICADO)
- https://www.dhl.com/discover/pt-br/taxes-and-customs/importacao-via-courier-rts (VERIFICADO)
- PDF da tabela de ICMS do Comsefaz (NÃO VERIFICADO); Agência Brasil, mar. 2025 (trecho); Serasa sobre a MP 1.357/2026 (NÃO VERIFICADO)
- ADI AN-136 (extrato VERIFICADO); TI SLYT614, SLVA963, SLMA002 (trechos NÃO VERIFICADOS)
- Posts de lançamento em kicad.org (trechos NÃO VERIFICADOS)
