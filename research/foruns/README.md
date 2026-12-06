# Pesquisa em fóruns: scanners Contex, fontes e placas (dez/2026)

Pesquisa feita pelo Rafael em outra conversa e guardada aqui sem mudanças no conteúdo (seções abaixo da linha). Conferências desta conversa, em 5/dez:

- **LPS Computer, fonte recondicionada: CONFERIDO.** Página do produto "HP Designjet 815mfp, 4200 Scanner, CC800 Copier Power Supply", peça Q1278-60072 (o endereço usa Q1278-60001). US$ 80,96, recondicionada e testada ligada, sem devolução da peça velha, garantia de 12 meses e devolução em 30 dias. A página não diz se há estoque nem se envia para fora dos EUA. Fonte: https://www.lpscomputer.com/collections/designjet-815mfp-800-copier-5500mfp-4200-scanner-parts/products/q1278-60001-designjet-815mfp-scanner-power-supply. **Decisão (5/dez): não seguir com a LPS.**
- **Hawk-Eye G36 = Vidar Nova 36e, código HC68A.** Os 5 primeiros caracteres do número de série identificam o modelo na Contex, então HC68A é o código que falta no e-mail para a Contex Scanner Parts.

---

Pesquisa em fóruns — scanners Contex, fontes e placas

Preparado para Rafael D’Andrea · CAMP · dezembro de 2026.

Escopo: HP 815mfp / Contex GB67M, fonte PPQ-1003D/R4, partida intermitente, interface FireWire, câmeras e calibração; referências para o Hawk G36. Pesquisa cruzada com os cartões do Trello e os relatórios já existentes no repositório. Relatos de terceiros não são diagnósticos do equipamento da CAMP.

O que ajuda mais agora

| Prioridade | Achado | Utilidade e limite |
| Alta | Elforum: PPQ-1003-R4 identificada também como PPQ-1003D | Descrição de componentes e circuito de partida da mesma família de fonte. Não há conserto comprovado na unidade da CAMP. |
| Alta | Copytechnet: 815mfp só inicia após reconectar a alimentação da placa | Sintoma muito próximo. Permite comparar alimentação, conectores e placas; não apresenta solução final publicada. |
| Alta | Copytechnet: falhas de imagem após substituição de várias placas | A última mensagem modifica a conclusão anterior sobre placa principal defeituosa: o autor volta a usar peças antigas e suspeita de conexões. |
| Média | Elektroda: Mean Well SP-320-24 com partida breve e desligamento | Caso resolvido pelo autor após corrigir ajuste de saída; modelo e controlador diferentes. Analogia de diagnóstico, sem valores transferíveis ao scanner. |
| Média | Contex: Hawk G36 = Vidar Nova 36e, HC68A | Equivalência confirmada pelo fabricante para ampliar a pesquisa de documentação. Não comprova intercâmbio de qualquer placa. |

1. Fonte PPQ-1003D / PPQ-1003-R4

F01 — Elforum: FAN4803 (ML4803)

Link: https://www.elforum.info/topic/33851-fan4803-ml4803/

- Discussão de 2010–2013; a unidade de Cat6 é identificada em 2011 como PPQ-1003-R4 e depois PPQ-1003D.
- A página pública confirma saídas nominais de 3,3 / 5 / 12 / 24 V e descreve resistor de 15 kΩ, zener de 13,6 V e transistor de partida. Também cita 2SC4242, FAN4803, retificadores e o ramo de 3,3 V com 2SA1020/TL431.
- O relatório existente no repositório registra orientações do moderador sobre eletrolíticos pequenos e a existência de um esquema desenhado à mão. Essa parte é uma referência anterior: a imagem não foi recuperada nesta pesquisa.
- Resultado: o relatório anterior informa abandono do reparo e compra de outra fonte. As sugestões não devem ser apresentadas como troca de componentes que comprovadamente resolveu o defeito.
- Aplicação: comparar a revisão física da fonte e localizar os blocos citados antes de transformar as hipóteses do Trello em testes.

Referência já existente: https://github.com/mullets/contex-scanner-reverse-engineering/blob/main/research/equivalentes-erros/07-europa-leste-turco.md

Cartão do esquema pendente: https://trello.com/c/mB2xylfJ

F02 — Elektroda: Mean Well SP-320-24 não parte

Link: https://www.elektroda.pl/rtvforum/topic3932342.html

- Novembro de 2022. Fonte com FAN4801; inicialmente acende por instantes e desliga.
- O autor testou capacitores e relatou efeito da temperatura. Ao constatar saída perto de 28 V, ajustou para 24 V; na conclusão atribuiu o desligamento à proteção ZD7/ZD8 e informou partida normal após o ajuste.
- Existe referência a um esquema anexado, cujo download exige login; o anexo é da SP-320, não da PPQ-1003.
- Aplicação: lembrar que ajuste de saída e proteção podem imitar falha de partida. O caso não determina o componente defeituoso nem autoriza usar o ajuste dessa fonte na PPQ.

F03 — Whirlpool: engenharia reversa com FAN4803 em outro equipamento

Link: https://forums.whirlpool.net.au/thread/380q8kq3?p=29

- Abril de 2020. Participantes do reparo de um clorador Zodiac TRi publicaram links para desenhos levantados da placa e distinguiram uma versão com FAN4803 de outra com controladores separados.
- A página contém o link para o conjunto de desenhos no Imgur: https://imgur.com/a/AIKYKI2
- Aplicação: referência de organização do levantamento de uma fonte com o mesmo controlador. Os desenhos do Imgur não foram inspecionados nesta rodada. O circuito é de outro produto e não substitui o esquema da PPQ.

F04 — Oficina Electrónica Pascual: mesma fonte e mesmo scanner

Link: https://electronicapascual.com/blog/?p=2133

- Referência encontrada no relatório espanhol já existente do repositório: postagem de 4/6/2013 sobre reparação de PPQ-1003-R4 usadas no HP 815mfp.
- O relatório registra partida aleatória, dependente de temperatura e tensões incorretas, mas nenhuma lista de componentes trocados ou causa raiz.
- Nesta rodada a página não pôde ser relida diretamente. É uma pista de assistência com experiência no modelo, sem disponibilidade atual confirmada.

Referência anterior: https://github.com/mullets/contex-scanner-reverse-engineering/blob/main/research/equivalentes-erros/02-espanhol.md

2. Partida, placa principal e FireWire

F05 — Copytechnet: 815mfp não liga; precisa reconectar energia

Link: https://www.copytechnet.com/forum/tech-support/hp/70307-hp-designjet-815mfp-wide-format-scanner-won-t-turn-on-help

- Tópico iniciado em 2012, com relato relevante de Plotterguy em janeiro de 2023.
- Descreve iniciar o scanner ao desconectar e reconectar a alimentação da placa principal, seguido de erros. Kiran Otter suspeita da fonte mesmo com tensões aparentemente corretas e menciona verificações de conexão e placas.
- A segunda página termina com a pergunta de Rafael, em 2024, sobre o resultado. Não há reparo final publicado.
- Aplicação: é o comparativo de sintoma mais próximo encontrado. Sustenta investigar a partida sob carga, mas não comprova que toda falha de comunicação venha da fonte.

F06 — Copytechnet: sua discussão de 2026

Link: https://www.copytechnet.com/forum/tech-support/hp/1648425-hp-815mfp-scanner-problem

- Relato de Código 10, necessidade de reconectar alimentação, recap e troca de interface sem resolver.
- Kiran aponta fragilidade mecânica do conector FireWire e menciona placas de interface/principal.
- Aplicação: preservar esse histórico nas próximas perguntas técnicas. As peças já trocadas e o resultado repetido devem acompanhar as medições recentes para evitar repetir sugestões anteriores.

F07 — Copytechnet: sua discussão de 2024

Link: https://www.copytechnet.com/forum/tech-support/hp/1588840-issue-connect-with-hp-designjet-815mfd-scanner-scanner-4200

- Contém as medições antigas de aproximadamente 2,9 V e 5,5 V e discussão sobre conector/interface.
- Não usar esses números como estado atual. O repositório já registra medições de dezembro de 2026 diferentes e dentro das faixas em uma partida boa.
- A possibilidade de outra interface mencionada na conversa não comprova uma conversão USB funcional para a sua revisão.

F08 — YoReparo: 815mfp não inicializa mesmo após trocar driver board

Link: https://www.yoreparo.com/es/impresoras/preguntas/6495767/hp-desingjet-815mfp-no-inicializa-no-da-leds-o-mensaje-de-error

- Referência do relatório espanhol existente: o LED da fonte acende ao retirar alimentação do ramo da driver board; trocar essa placa não teria resolvido.
- Resultado anterior registrado: sem respostas conclusivas. A página não foi recuperada diretamente nesta rodada.
- Aplicação: outro caso de interação entre fonte e carga; não permite concluir se a carga está normal ou a fonte está fraca.

F09 — Elektroda: Océ TCS400 aparece e desaparece no FireWire

Link: https://www.elektroda.pl/rtvforum/topic2623297.html

- Agosto–outubro de 2013. Dispositivo é detectado e desaparece repetidamente. Trocas de cabos, computadores e reinstalação de drivers não resolveram.
- O autor suspeita da placa de interface, sem solução publicada.
- Aplicação: comparação da enumeração intermitente. A compatibilidade de placas com o 815mfp não foi estabelecida.

3. Câmeras, costura e calibração

F10 — Copytechnet: HP 4500 só digitaliza o centro e depois produz imagem preta

Link: https://www.copytechnet.com/forum/tech-support/hp/145990-hp-designjet-4500-scanner-after-a-while-starts-only-scanning-center-one-third-only/page2

- Abril–maio de 2020. Leitura da segunda página é essencial.
- O autor trocou placa principal, driver, fonte, câmeras e motores. Em 5/5 relatou funcionamento após apagar parâmetros e recalibrar. Em 8/5 atribuiu a falha à placa principal.
- Em 9/5 corrigiu a conclusão: recolocou peças originais, o problema central reapareceu uma vez e passou a suspeitar de conexões intermitentes; também descreveu pinos de câmera dobrados e ajuste mecânico.
- Resultado: melhora relatada, com causa e estabilidade final incertas. Não é prova de que trocar a placa principal resolveu definitivamente.
- Aplicação: documentar a sequência e os parâmetros depois de cada troca, conservar backups e verificar conexões antes de condenar várias placas. Não apagar calibração sem backup e meios de recalibrar a unidade correta.

F11 — Copytechnet: erro 50-195, stitch write failed, HP 4200

Link: https://www.copytechnet.com/forum/tech-support/hp/132620-system-error-50-195-on-hp-designjet-scanner-4200-and-sm-firmware-error-etc

- Novembro–dezembro de 2018. Kiran sugere verificar o o-ring usado como correia no ajuste da câmera. O autor relata que um técnico deixou câmeras sem fixação adequada.
- A conversa alerta para a dificuldade de recuperar o alinhamento após mexer na posição das câmeras. Não há conserto final confirmado.
- Aplicação: hipótese mecânica para falha de costura; não implica que esse seja o defeito do Hawk nem recomenda soltar câmeras para testar.

F12 — Copytechnet: câmeras do 815mfp com luminosidades diferentes

Link: https://www.copytechnet.com/forum/tech-support/hp/107270-hp-designjet-815mfp-camera-darkness-differences

- Maio de 2016. Relato de diferença entre câmeras apesar de calibração; sugestões incluem correia/o-ring, fio de costura e lâmpada.
- Não há solução final publicada.
- Aplicação: distinguir erro óptico/mecânico de falha elétrica. A sugestão de troca cruzada de placas no fórum precisa ser confrontada com revisão e calibração antes de qualquer execução.

F13 — Elektroda: padrões de ajuste do HP 4200 / Contex GC67M

Link: https://www.elektroda.pl/rtvforum/topic3587194.html

- Junho de 2019. Cita Focus Adjustment Pattern Q1261-60037 / Q1278-60012 e Optical Adjustment Pattern Q1261-60038 / Q1278-60013.
- O autor procura arquivos para reproduzir os padrões; uma resposta recomenda o original emprestado. Nenhuma reprodução validada aparece.
- Aplicação: códigos para procurar padrões de serviço. Não confundir padrão de geometria/foco com alvo de cor ou transferir esses códigos ao HD Ultra sem confirmar o manual.

F14 — Startcopy: Contex FSP5000 DSP, padrão de LEDs e lâmpadas

Link: https://www.startcopy.su/forum/m/15089.html

- Outubro de 2014. Resultado indexado mostra uma piscada de diagnóstico e duas do indicador das setas; troca de lâmpadas e limpeza não teriam ajudado. Uma resposta aponta manual de serviço de família antiga.
- Leitura parcial pelo resultado de busca; página completa não recuperada nesta rodada. Modelo diferente: sem equivalência de código de LEDs confirmada com o 815mfp.
- Aplicação: pista documental, com prioridade menor do que o manual específico e os casos do próprio 815mfp.

4. Peças e doadores: separar anúncio de disponibilidade

| Referência | Situação verificada | Uso |
| https://www.copytechnet.com/forum/tech-support/for-sale-trade-wanted/114196-hp-designjet-815mfp-needs-work-designjet-4200-scanner-for-parts-others | Oferta histórica de 2017; nenhuma disponibilidade atual confirmada | Histórico de doadores e participante com unidades 815/4200. |
| https://www.elektroda.pl/rtvforum/topic4171772.html | Doação de TCS400 anunciada em abril de 2026; autor confirmou em 8/8/2026 que já entregou | Oferta encerrada. Não apresentar como equipamento disponível. |
| https://www.lpscomputer.com/collections/designjet-815mfp-800-copier-5500mfp-4200-scanner-parts/products/q1278-60001-designjet-815mfp-scanner-power-supply | Catálogo identifica fonte recondicionada Q1278-60072 para 815mfp, 4200 e CC800 | Referência comercial; estoque, frete e custo final precisam de confirmação. |

Kiran Otter aparece em várias discussões com conhecimento de scanners antigos e ofereceu placas/fonte em 2020. Isso demonstra experiência e disponibilidade histórica, não estoque atual. Não foi enviada nenhuma mensagem.

5. Referências técnicas para conferir os relatos

- Datasheet oficial Mean Well PPQ-1003: https://www.meanwell.com/Upload/PDF/PPQ-1003/PPQ-1003-SPEC.PDF
  - A variante D possui saídas nominais 3,3 / 5 / 12 / 24 V. A tabela informa carga mínima de 2 A em CH2 e 0,2 A em CH3. As faixas e cargas precisam ser consideradas em testes fora do scanner; não equivalem a confirmar a revisão OEM nem a pinagem do chicote.
- Página oficial Hawk-Eye: https://contex.com/support/hawkeye/
  - Confirma Hawk-Eye G36 / Vidar Nova 36e, código HC68A; Cx36 / Nova XP36 é HA68A, modelo distinto. Oferece referências de firmware, Scanner Maintenance e WIDEsystem antigos. Nenhum firmware foi instalado.
- Procedimento da AKAD para Hawk G36, Chameleon G600 e Cougar G600: https://suporte.akad.com.br/suporte/procedimentos/contex/Como-calibrar-e-alinhar-HAWK-EYE-G36-CHAMELEON-G600-COUGAR-G600.pdf
  - Exige Scanner Maintenance, folha apropriada e aquecimento superior a uma hora. É calibração operacional, sem substituir diagnóstico de uma câmera que não inicializa.

6. Fóruns para continuar, por utilidade observada

| Comunidade | Link | Evidência / foco |
| Copytechnet | https://www.copytechnet.com/ | Discussões diretamente sobre 815mfp/4200/4500; atividade recente observada na pesquisa. Prioridade para hardware do scanner. |
| Elforum | https://www.elforum.info/ | Melhor correspondência encontrada para o circuito PPQ-1003-R4; o tópico relevante é antigo. |
| Elektroda | https://www.elektroda.pl/rtvforum/ | Casos técnicos de fontes, FireWire e padrões; publicações recentes no fórum, embora vários casos específicos sejam históricos. |
| EletrônicaBR | https://eletronicabr.com/forums/ | Atividade recente observada; reparo de fontes em português. Sem caso específico confirmado de PPQ-1003 nesta busca. |
| All About Circuits | https://forum.allaboutcircuits.com/ | Área de reparo ativa observada; útil para revisão de circuito. Sem solução específica encontrada para o scanner. |
| Signs101 | https://www.signs101.com/ | Comunidade de impressão e grande formato com atividade recente observada. |
| PrinterKnowledge | https://www.printerknowledge.com/ | Atividade recente observada; mais voltado a impressão/cor. |
| EEVblog | https://www.eevblog.com/forum/repair/ | Acesso de pesquisa limitado por robots; nenhum caso Contex útil confirmado nesta rodada. |
| Badcaps | https://www.badcaps.net/forum | Busca direcionada a FAN4803 sem resultado útil; atividade atual não validada. |

7. Como usar os achados na bancada

1. Partida: manter separados os estados de falha e de partida boa. As medidas estáticas recentes não descartam quedas rápidas, ripple ou sequência incorreta, mas os fóruns também não provam que esses fenômenos estejam presentes.
2. Conexões: conferir integridade e revisão dos conectores, chicotes e placas com o equipamento desligado; evitar que sucessivas trocas alterem várias variáveis ao mesmo tempo.
3. Calibração: registrar quais placas e parâmetros estavam em uso em cada ensaio. Preservar firmware/parâmetros antes de qualquer gravação ou limpeza de blocos.
4. Fonte: usar os relatos da PPQ para localizar circuitos e elaborar medições discriminantes. Não transformar uma sugestão de recap em diagnóstico fechado. Ensaios no primário energizado exigem instrumentação e técnica apropriadas; não usar o terra de osciloscópio comum como referência do primário.
5. Hawk: ampliar a busca por HC68A e Vidar Nova 36e, conservando a distinção dos modelos HA68A/HB68A e sem presumir compatibilidade de peças.

8. Contexto consultado e limites

Trello: https://trello.com/b/9fIjlA5Q/scanners-contex-reparo-e-engenharia-reversa — 71 cartões em 9 listas lidos para orientar esta pesquisa.

Repositório: https://github.com/mullets/contex-scanner-reverse-engineering

A busca interna do Copytechnet por 815mfp retornou 56 resultados em quatro páginas; foram examinadas também buscas por Contex e fonte/câmera. Os demais achados vieram de busca pública e leitura das páginas disponíveis. Os relatórios já existentes foram usados para localizar fontes, explicitamente identificadas acima quando não relidas diretamente.

Não foi localizado um conserto publicado e comprovado que resolva simultaneamente a partida por reconexão e o Código 10 na revisão da CAMP. A imagem do esquema romeno continua pendente. Não foram enviados pedidos, feitas compras, alterados cartões ou executadas intervenções no equipamento.
