# 11 - Projetos abertos e projetos de referência que já resolvem parte do problema

English version: [11-open-projects-and-reference-designs.en.md](11-open-projects-and-reference-designs.en.md)

Pesquisa na web em 5 dez. 2026. Rótulos: VERIFICADO (lido na página ou no texto do resultado de busca), NÃO VERIFICADO (não aberto ou não confirmado). Nada aqui foi testado.

## Resumo (pt-BR)

- A comunidade de computadores antigos (Mac 68k, Amiga, Apple II, PC XT/AT) já resolveu o mesmo problema: trocar uma fonte multitrilho velha por uma fonte Mean Well comprada pronta, mais uma placa pequena de adaptação. É o caminho mais parecido com o nosso.
- A TI tem projetos de referência abertos com a mesma arquitetura que escolhemos (entrada de 24 V, fusível eletrônico na entrada, conversores redutores, ordem de subida e aviso de falha de energia), mas com correntes menores (3 A).
- Há um produto pronto, o PN Labs Power Pal (14,5-52 V para 12 / 5 / 3,3 V, até 160 W), que cobre quase tudo; falta confirmar se o 5 V ajusta para 5,3 V e se chega ao Brasil.
- Nenhum projeto aberto encontrado entrega exatamente 5,3 V / 10 A + 3,3 V / 10 A + 12 V + 24 V. O que dá para aproveitar: a arquitetura dos projetos da TI e a solução "Mean Well + adaptador" dos computadores antigos.

## 1. Substitutos de fonte para computadores antigos (os mais próximos em espírito)

| Projeto | O que faz | Arquivos | Rótulo |
|---|---|---|---|
| CayMac "Power Up", substituto de fonte Mean Well para IIsi / estilo LC | Kit de PCB que cabe na carcaça da fonte original e usa módulos Mean Well IRM separados (ex.: IRM-60-5 para 5 V 10 A, IRM-10-12 para 12 V) mais um relé | Vendido como kit de PCB; disponibilidade dos arquivos de projeto não conferida | VERIFICADO (tópicos de montagem no tinkerdifferent.com) |
| Fonte ATX para Macintosh IIcx (projeto compartilhado no PCBWay, J. Lazarewicz, 2021) | Fonte AC-DC Mean Well de 12 V + picoPSU adaptadas ao conector original de 10 pinos, dentro da carcaça original | PCB pode ser encomendada no PCBWay; download de esquema/Gerber não informado; CC BY-NC | VERIFICADO (página do projeto em pcbway.com) |
| Tópico do 68kmla "designing the ideal ATX power supply replacement for vintage Macs" | Discussão que converge para: fonte regulada de 12 V + conversores DC-DC para os outros trilhos; notas sobre a regulação cruzada de fontes ATX com carga desbalanceada entre 5 V e 12 V | Só discussão | VERIFICADO (68kmla.org) |
| ATX4VC (dekuNukem) | De ATX 24 pinos para +12/+5/+3,3 V com fusível e -5/-12 V de baixa corrente, para hardware antigo | Código aberto, segundo o projeto; vendido no Tindie | VERIFICADO (Tindie, Hackster) |
| ATX2AT Smart Converter (Doc TB) | De ATX para AT com monitoração de corrente e tempo de reação a sobrecorrente programável | Código aberto, segundo artigo do Hackaday | VERIFICADO (Hackaday) |
| Substituto para Amiga 500 com Mean Well GP50A (techtravels.org) | Acrescenta resistores de carga mínima em +12 V e -12 V, porque a unidade Mean Well precisa deles para ficar dentro da especificação | Artigo de montagem | VERIFICADO |

Relevância: o padrão "unidade Mean Well certificada + pequena placa adaptadora dentro da carcaça original" foi comprovado muitas vezes. A montagem do Amiga também mostra o problema de carga mínima que suspeitamos existir na nossa PPQ.

## 2. Projetos de referência da TI com a nossa arquitetura (entrada de 24 V, fusível eletrônico, conversores buck, sequenciamento)

| Projeto | Conteúdo | Relevância | Rótulo |
|---|---|---|---|
| TIDA-010009, fonte auxiliar com entrada de 24 V para servoacionamentos | Fusível eletrônico industrial na entrada (UV/OV programáveis, polaridade reversa, curto-circuito), buck síncrono LMR33630 de 5 V / 3 A, fusível eletrônico TPS26630 numa saída de 24 V / 2 A, trilhos de 3,3 / 2,5 / 1,2 V com sequenciamento de 10 ms; 114 x 77,47 mm; arquivos de projeto publicados pela TI | Mesma arquitetura da nossa placa, com corrente menor; blocos de fusível eletrônico e de sequenciamento reaproveitáveis | VERIFICADO (página da ferramenta em ti.com e TIDUED0) |
| TIDA-010011, arquitetura de alimentação para módulo processador de relé de proteção | Entrada de 5/12/24 V; fusível eletrônico TPS2660 no 24 V, fusíveis eletrônicos TPS2595, sequenciador, supervisor de falha de energia TPS3705, vários conversores buck e módulos | Exemplos de detecção de falha de energia e de layout de fusível eletrônico | VERIFICADO (ti.com, TIDUEL1) |
| TIDA-010255 (TIDUF28) | Entrada de 24 V ±20 %, trilhos de ponto de carga não isolados de 12 V, 5 V e 3,3 V, diodo contra polaridade reversa | Exemplo simples de 24 V para 12/5/3,3 V | VERIFICADO |
| TIDT398 | Referência automotiva: saídas de 3,3 V e 5 V, cada uma até 20 A | Layout e componentes para 3,3/5 V de alta corrente | VERIFICADO (somente título/descrição) |

## 3. Placas abertas de hobby (corrente menor, só como referência de layout)

| Projeto | Trilhos | Rótulo |
|---|---|---|
| red-scorp/DC-DC (GitHub) | Módulos buck LM3150: 3,3 V, 5 V, 12 V a 5 A (10 A de pico), 40 x 24 mm; arquivos CAM, BOM e pick-and-place da JLCPCB | VERIFICADO |
| electronics-lab EL154163 | Entrada de 18-24 V, saída de 3,3 / 5 / 12 V, hardware aberto com Gerbers | VERIFICADO (corrente não lida) |
| MUREX Power Board v2.0 (ROV) | 12 V / 5 V / 3,3 V, baseada no TPS568230, esquema em PDF do KiCad | VERIFICADO |
| Reddit r/arduino "Buck converter with 3 high-current outputs" | Entrada de 13-24 V; 12 V 4 A, 5 V 10 A, 3,3 V 8 A | VERIFICADO (texto do post); arquivos de projeto não encontrados |

## 4. Produto pronto que vale conferir

- **PN Labs Power Pal**: entrada de 14,5-52 V para saídas de 12 V, 5 V e 3,3 V, 160 W contínuos / 250 W de pico, proteções embutidas e partida suave (anúncio na RobotShop). Com uma unidade Mean Well de 24 V, cobriria 12, 5 e 3,3 V; o 24 V viria direto do barramento. NÃO VERIFICADO: se a saída de 5 V pode ser ajustada para 5,3 V, as correntes por trilho, sequenciamento/PG, e disponibilidade ou importação para o Brasil.
- DFRobot DFR1015 (3,3/5/9/12 V selecionável, 5 A no máximo com dissipador): pequeno demais para os trilhos de 10 A.

## 5. O que isso significa para o nosso plano

1. O plano em etapas do relatório 10 é sustentado pelo que outros fizeram: unidade(s) Mean Well certificada(s) mais um pequeno adaptador, antes de qualquer placa própria de alta corrente.
2. Se uma placa própria ainda for necessária, partir dos blocos do TIDA-010009 / TIDA-010011 (fusível eletrônico na entrada, sequenciamento, falha de energia) e escalar os estágios de 5,3 V e 3,3 V para 10 A com os componentes dos relatórios 03 e 04.
3. O Power Pal é o único produto de prateleira que poderia substituir três dos nossos quatro trilhos numa só unidade; conferir o ajuste para 5,3 V e a disponibilidade no Brasil antes de tudo.
