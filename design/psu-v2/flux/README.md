# Saída do agente do Flux (5/dez/2026)

Projeto: https://www.flux.ai/mulletsp/contex-gb67m-psu-v2-hp-designjet-815mfp~00 (privado). Thread "Schematic v1".

**Resultado: nenhum componente foi desenhado.** O agente gastou 15,9 ACUs (os créditos da assinatura) em pesquisa e planejamento e parou por falta de créditos antes de desenhar o esquema. O projeto no Flux tem 0 componentes e 0 redes. O que ele produziu está guardado aqui, porque serve para desenhar o esquema em KiCad (grátis):

- `01-project-specification.en.md`: especificação e orçamento de potência.
- `02-schematic-capture-notes.en.md`: notas do circuito proposto.
- `03-executor-report.en.md`: relatório completo, com peças, estoque, fórmulas dos datasheets e valores calculados.

## Pontos levantados pelo agente que precisam de decisão (padrão proposto entre parênteses)

1. Subtensão no 24 V desliga tudo ou só avisa? (só avisa)
2. Janelas de 12 V e 24 V travam a fonte? (só avisam; os comparadores de sobretensão em 13,3 V e 26,0 V travam)
3. Limite do fusível eletrônico do 24 V: o TPS26600 vai até ~2,23 A (2,0 A com trava; pode precisar de outro chip depois de medir o pico dos motores)
4. Fusível de entrada (10 A rápido; pode virar retardado depois de medir a corrente de partida)

## Problemas técnicos apontados
- Os dois estágios de sobretensão do 3,3 V (3,547 V e 3,602 V) se encostam no pior caso a 50 °C: a ordem de disparo não é garantida. Precisa de referência mais precisa ou limiares mais afastados.
- O LTC3833 não tem saída diferencial: o sensor remoto usa VOSNS+/VOSNS−. O teto local de 5,30 V precisa de um laço de controle extra (OPA333), cuja estabilidade só se confirma em bancada.
- HRP-150-24 no limite se todas as saídas estiverem no máximo da PPQ (~110 W mais perdas e motores). Medir as correntes reais (OD-1).
- Estoque baixo: indutor SRP1265A-2R2M (11 na LCSC) e LM4040A20 (24 na LCSC); LTC3833 só na Digi-Key/Mouser.
