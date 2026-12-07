# Solução barata para alimentar o HP 815mfp (Contex GB67M)

> **Revisão 7/dez: não validada para conexão ao scanner.** Proteção, corrente contínua, temperatura, sequência e resposta transitória precisam ser ensaiadas com carga de teste. O custo anterior não inclui uma proteção de sobretensão já validada.

English version: [cheap-psu-solution.md](../en/cheap-psu-solution.md)

Status: **plano, ainda não montado nem testado** (05/12/2026).
Objetivo: entregar 3,3 V e 5,3 V ajustáveis e corretos no J18, sem depender da fonte original PPQ-1003D. Usa material que já temos.

## Por que este caminho

- Fato: a PPQ-1003D não parte de forma confiável (é preciso replugar o J18). Uma fonte ATX de PC parte na primeira tentativa.
- Fato: a ATX não entrega 5,3 V. O 5 V dela fica abaixo da faixa do scanner (5,3 V, +0/−0,1 V).
- Fato: o 3,3 V da ATX não é ajustável. A queda nos fios tira o trilho da faixa (±0,1 V).
- Decisão: usar da ATX só o 12 V e gerar 5,3 V e 3,3 V com módulos redutores ajustáveis, regulados no próprio J18.

## Esquema de blocos

```
ATX (HP) 12 V ──┬── fusível F1 ── módulo redutor A ── TVS D1 ──► 5,3 V  (J18)
                ├── fusível F2 ── módulo redutor B ── TVS D2 ──► 3,3 V  (J18)
                ├── fusível F3 ───────────────────── TVS D3 ──► 12 V   (J18)
                └── fusível F4 ── conversor 12→24 V ─ TVS D4 ──► 24 V   (J18)
ATX terra (preto) ──────────── terra comum de tudo ──────────► GND (J18)
ATX PS_ON (verde) ── chave ── terra   (liga e desliga a ATX)
```

Opcional: se o 12 V medido no J18 ficar abaixo de 12,0 V, use um terceiro módulo redutor alimentado pelo 24 V, ajustado para 12,5 V, no lugar da ligação direta.

## Material

| Item | Quantidade | Custo | Observação |
|---|---|---|---|
| Fonte ATX do HP | 1 | R$ 0 | já temos |
| Conversor 12→24 V CY12S24V5A4L (5 A) | 1 | R$ 0 | já temos |
| Módulo "Conversor DC-DC Buck 300W 20A Step Down Ajustável" | 2 | R$ 99,80 | capacidade, aquecimento e resposta ainda não medidos; anúncio não é especificação validada |
| Porta-fusível de lâmina (mini) em linha com fusíveis | 4 | ~R$ 12 | valores abaixo |
| Diodos supressores TVS | 4 | ~R$ 8 | modelos abaixo |
| Fios e adaptadores de pinos | — | R$ 0 | os da montagem atual |
| **Total** | | **~R$ 120** | |

Fora do plano: extensor ATX, conectores novos e alicate de crimpar. Usamos os adaptadores de pinos que já estão nos conectores originais.

## Proteção

Risco principal: falha do conversor aplicar a entrada à saída. A combinação TVS + fusível proposta **não garante proteção da lógica nem abertura a tempo**. Standoff não é tensão de clamp. O SMCJ6.0A tem ruptura 6,67–7,37 V e clamp de até 10,3 V na corrente de ensaio [fabricante](https://www.diodes.com/part/view/SMCJ6.0A). Os valores abaixo são candidatos históricos, não proteção aprovada. Exige dimensionamento de limiar, tolerância, tempo de reação, energia/I²t e coordenação com a fonte; avaliar corte de sobretensão ou crowbar projetado e ensaiado, sem selecionar peças antes desses cálculos.

| Trilho | Fusível (entrada) | TVS (saída, entre trilho e terra) | Observação |
|---|---|---|---|
| 5,3 V | 5 A | SMCJ6.0A (bloqueio 6,0 V) | bloqueio acima de 5,3 V para não conduzir em operação normal |
| 3,3 V | 3 A | TVS unidirecional de bloqueio 3,3–3,6 V | **não selecionado**: conferir curva, corrente, tolerância e clamp real; não inferir proteção pelo standoff |
| 12 V | 5 A | SMCJ13A (bloqueio 13 V) | |
| 24 V | 5 A na entrada do conversor | SMCJ26A (bloqueio 26 V) | |

Os fusíveis são **provisórios**. Ajuste-os depois de medir a corrente real de cada trilho (porta 0 do roteiro): use cerca de 1,5 a 2 vezes a corrente de entrada medida.

## Montagem e ajuste

**Sequência adiada no scanner:** concluir primeiro proteção, pinagem e ensaio sob carga, incluindo partida/desligamento. Os passos abaixo preservam a proposta original; não são uma montagem já aprovada.

1. **Antes de ligar ao scanner, ajuste cada módulo sem carga.** Módulos novos costumam vir com saída em valor aleatório. Leve o módulo A a 5,30 V e o módulo B a 3,30 V, medindo na saída.
2. **Confira o 12 V da ATX sem carga no 5 V.** Fontes ATX antigas regulam o 12 V junto com o 5 V. Se o 12 V passar de 12,6 V ou ficar abaixo de 11,4 V, coloque um resistor de 10 Ω / 5 W no 5 V da ATX (cerca de 0,5 A de carga).
3. **Ligue o terra primeiro.** Todos os negativos (ATX, módulos, conversor 24 V) vão para o mesmo ponto de terra, que segue até o J18. Use fio de 18 AWG ou mais grosso no 5,3 V e no terra. Se o fio for mais fino, dobre-o.
4. **Ligue os trilhos ao J18 pelos adaptadores de pinos.** A pinagem do J18 está **NÃO VERIFICADA**: confira cada pino com multímetro (ou pelas fotos dos adaptadores) antes de energizar.
5. **Faça o ajuste fino no J18, com a placa ligada.** Gire o trimpot de cada módulo até o J18 mostrar 5,30 V e 3,30 V, o que desconta a queda nos fios. Meta para 5,3 V: entre 5,25 e 5,30 V (o limite superior é rígido). Meta para 3,3 V: entre 3,25 e 3,35 V.
6. **Teste de partida:** 30 partidas a frio seguidas (porta 2 do roteiro), anotando quantas o scanner inicializa e se a FireWire enumera.

## Riscos conhecidos

- A capacidade contínua e o aquecimento desses módulos são desconhecidos; medir com carga de teste. Não assumir folga com base nos 20 A do anúncio.
- O ripple dos módulos baratos é maior que o de uma fonte boa. Meça com osciloscópio no J18 e compare com o da PPQ-1003D.
- A ordem de subida dos trilhos muda em relação à fonte original. Se a placa não resetar direito, esse é o primeiro suspeito.
- O tipo de placa LME ou LMF ainda é desconhecido. No LMF, o 3,3 V da placa principal vem da LMF.

## Fontes prontas avaliadas (05/12/2026)

Pesquisa em lojas brasileiras (Magalu, KaBuM!, Mercado Livre). Nenhuma fonte pronta saiu mais barata que os módulos.

| Trilho | Fonte pronta | Preço | Comparação |
|---|---|---|---|
| 5,3 V | Colmeia 5 V 10 A com trimpot (faixa típica ±10%, chega a 5,5 V) | R$ 84,55 | módulo: R$ 49,90 |
| 5,3 V | Mean Well LRS-50-5 | R$ 150,14 | módulo: R$ 49,90 |
| 3,3 V | Nenhuma fonte 3,3 V barata encontrada no Brasil (a LRS-50-3.3 custa cerca de US$ 14 fora, sem oferta nacional achada) | — | módulo: R$ 49,90 |
| 12 V | Colmeia 12 V 10 A | R$ 36 a 49 | ATX: R$ 0 |
| 24 V | Colmeia 24 V 5 A | R$ 60,43 | conversor: R$ 0 |
| 5/12/24 V | Mean Well RT-65 (três saídas; a RT-65C custa R$ 252,36 no Mercado Livre) | ~R$ 250 | sem 3,3 V; 5 V só 4 A |

Achado barato a investigar: fonte Cisco "Fontek" 5 V 10 A usada, R$ 29,08. Não se sabe se o 5 V ajusta até 5,3 V.

## Alternativas, se esta falhar

- Fonte Mean Well LRS-75-24 (R$ 195,28) no lugar da ATX e do conversor, alimentando os módulos. Só serve se o consumo total ficar abaixo de 75 W.
- Mean Well HRPG-150-5 e HRPG-150-3.3 com sensor remoto: tensão exata no J18, custo bem maior.
- A placa própria psu-v2 (em pausa) está em [design/psu-v2](../../design/psu-v2/README.md).
