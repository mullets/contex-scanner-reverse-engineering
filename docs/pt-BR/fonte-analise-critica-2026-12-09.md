# PPQ-1003D — revisão crítica da fonte em 9/dez/2026

Status: análise de documentos, logs e duas fotografias. Nenhuma medição nova ou intervenção física executada. Base do repositório: a45921e42609ee115d12e7bc06d2e4964463c63b.

## 1. Conclusão de trabalho

Há motivo forte para investigar alimentação, mas não para afirmar que a fonte danificou permanentemente a FireWire. O [log de 9/dez](../../logs/console/2026-12-09-1020-PRIMEIRO-LOGIN-SBP-OK-imac-xp.txt) registra SBP LOGIN, resposta sem informação adicional de erro, TEST UNIT READY e INQUIRY com transferência de dados. A configuração registrada inclui PPQ recapada, cabo novo e host/scanner na mesma régua. Como várias condições mudaram, não se atribui o sucesso ao recap sozinho. A sequência termina em comando SCSI 1Eh não suportado e logout: esse evento, por si, não é falha de alimentação.

O [estado-atual.md](estado-atual.md) ainda declara revisão de 7/dez. Consultar os logs de 8–9/dez antes de tratar sua descrição de ausência de login como atual.

## 2. Quatro problemas distintos

| Sintoma | Candidatos | Evidência discriminante ainda necessária |
|---|---|---|
| Fonte sem saída ou tentando partir | alimentação auxiliar/VCC, controle, proteção, montagem | forma de onda das saídas sob carga conhecida; diagnóstico do primário por técnico equipado |
| Saídas presentes, painel não inicia | sequência/reset, contato, queda nos retornos, carga do scanner | registrar se os trilhos existem na IMDB durante a falha e comparar com partida boa |
| Chiado | operação fora da carga especificada, oscilação, componentes magnéticos, proteção repetitiva | correlação com carga e saídas; som isolado não identifica componente |
| Perda de comunicação | cabo/porta/terra, alimentação local, protocolo/driver | console e host sincronizados, trilhos observados na mesma condição |

Não reproduzir a falha reencaixando J18 energizado. Recuperação por reencaixe é um registro histórico, não procedimento de teste.

## 3. O que o recap realmente demonstrou

Segundo a [lista de componentes](fonte-ppq-lista-componentes.md):

- C9 tinha solda rachada: evidência concreta de problema de conexão, sem demonstrar que era a única causa.
- C40 foi montado como 1 µF e depois corrigido para 4,7 µF. Uma diferença por fator 4,7 pode alterar uma constante de tempo, mas a função exata do nó exige rastreamento; não atribuir a ele um modo de falha sem isso.
- C44/C49/C51 aparecem como 1200 µF na fonte do Vagner e 2200 µF no reparo anterior da própria. A comparação não é prova automática do valor original de toda revisão: verificar revisão da placa, fotos e identificação das posições.
- A 2200 µF, a capacitância é aproximadamente 83% maior que a 1200 µF. À mesma tensão, carga elétrica e energia armazenada aumentam na mesma proporção. Isso pode mudar a partida, mas não prova sobrecarga nem overshoot; ESR, corrente de ripple, carga e compensação também importam.
- C43 de 22 µF/25 V versus 22 µF/50 V: a tensão impressa é limite do componente, não tensão imposta ao circuito. Restaurar a especificação correta é apropriado; a diferença de tensão nominal, sozinha, não explica a falha.
- ESR de 1,1–1,2 ohm nos três capacitores grandes não basta para condenar todos sem conferir instrumento, contato, método e peça de referência. Capacitância dentro da tolerância tampouco certifica funcionamento sob ripple.
- HYNCDZ/Ketuo sem série identificada significam especificações não verificadas; marca isolada não comprova defeito. Um capacitor low-ESR aleatório ou polímero também não é substituição automaticamente correta.

A retrospectiva registra componentes inicialmente esquecidos, reparos de ilhas e emenda de ZD8. A continuidade dos reparos e a configuração FINAL montada têm precedência sobre novas trocas especulativas.

## 4. Partida e proteção: evitar a conclusão errada

O datasheet Fairchild do FAN4803 descreve habilitação em torno de 12 V e desligamento próximo de 9,1 V por UVLO. Uma alimentação auxiliar que não sustente o controlador pode produzir tentativas repetidas. Aplicar esse mecanismo ao C19 desta placa exige confirmar sua conexão; sua posição não basta.

O datasheet Mean Well distingue limitação por sobrecarga, com recuperação automática, de sobretensão com desligamento que exige reenergização. Logo:

- recuperação histórica por tirar e colocar J18, mantendo AC, enfraquece a hipótese de OVP travada como explicação única;
- não prova que o contato seja a causa: retirar carga também pode alterar condições de controle;
- recuperação só após retirar AC é compatível com trava, mas não a identifica sem outras observações.

Os limites de disparo da OVP NÃO são limites aceitáveis para alimentar o scanner. Uma saída abaixo do disparo ainda pode exceder a faixa do equipamento.

Não usar ESP32, divisor improvisado ou osciloscópio portátil a bateria como substituto de instrumentação adequadamente isolada para o primário. As sugestões históricas de medição do VCC nesse lado exigem revisão profissional; não são necessárias para a primeira rodada no secundário.

## 5. Carga mínima e malha de 3,3 V

A tabela do modelo D especifica mínimo de 2 A no canal de 5 V e 0,2 A no de 12 V. Portanto, ensaio sem carga, ou com carga apenas no 5 V, não é ensaio completo nas condições especificadas.

Como cálculo de dimensionamento, não instrução para montar: 2 A em 5 V equivalem a 2,5 ohm e 10 W; 0,2 A em 12 V equivalem a 60 ohm e 2,4 W. A potência nominal do resistor precisa considerar dissipação e montagem; um resistor de 10 W dissipando 10 W não tem folga térmica. Preferir carga de bancada adequadamente dimensionada.

O bloco de mag-amp do 3,3 V torna plausível uma interação com o canal principal, mas não permite presumir que toda queda no 3,3 V venha do regulador. Primeiro comparar tensão na fonte, no conector e junto da IMDB, incluindo o retorno. Se 5 V permanecer estável e só 3,3 V variar na própria fonte, a investigação se concentra no ramo de 3,3 V; se ambos variarem, examinar também alimentação/controle comum.

## 6. Fotografias e identificação

Foram inspecionadas IMG_5914 (centro/optos) e IMG_5915 (saídas/SVR2/Q4). A primeira é de uma fase com capacitores retirados; não representa necessariamente o estado final. A serigrafia SCR1 próxima do controlador não demonstra sozinha ausência atual do tiristor. Não afirmar que a OVP está desabilitada só por essa foto.

Os documentos divergem entre U3 e U5 para o FAN4803 e o CI secundário. Usar temporariamente identificadores funcionais: controlador primário, CI secundário, opto esquerdo/direito. Fotografar marcação e serigrafia juntas antes de orientar medições por referência. A associação de cada opto à realimentação ou OVP precisa de continuidade, não da posição esquerda/direita.

## 7. Próxima rodada proposta

1. Consolidar lista saiu/voltou e configuração atual, polaridades, continuidade de ilhas/emendas, presença e orientação dos componentes mexidos. Trabalho a frio, com condições elétricas seguras.
2. Fonte em bancada adequada, sem o scanner como primeira carga; ensaio com cargas documentadas dos canais especificados.
3. Registrar se a falha é ausência de saída, subida/recuo ou saídas estáveis com scanner parado. O DSO152 ajuda em eventos lentos; sua banda de 200 kHz não exclui picos rápidos.
4. Confirmadas as saídas, comparar partidas com referência correta mantendo placa, firmware, painel, cabos e host. O ATX abaixo da faixa não é referência definitiva.
5. Priorizar contato/retorno e reset se as saídas estiverem estáveis durante falha do painel; priorizar fonte se o problema aparecer também sob carga de teste.
6. Medições do VCC/PFC no primário ficam para técnico com instrumentação apropriada se os ensaios anteriores não isolarem a falha.

## Fontes

- [Mean Well PPQ-1003, revisão 2015, tabela modelo D e proteções](https://www.meanwellaustralia.com.au/sites/default/files/2024-09/MEAN%20WELL%20PPQ-1003%20DATA%20SHEET.pdf).
- [Fairchild FAN4803, revisão 1.2.3, datasheet original hospedado pela DigiKey](https://media.digikey.com/pdf/Data%20Sheets/Fairchild%20PDFs/FAN4803.pdf).
- [Retrospectiva do recap](fonte-retrospectiva-2026-12-08.md), [inventário e correções](fonte-ppq-lista-componentes.md).
- [Foto IMG_5914](../../hardware/photos/2026-12-08_psu-rafael-desmontada/16-IMG_5914-centro-optos.png) e [IMG_5915](../../hardware/photos/2026-12-08_psu-rafael-desmontada/17-IMG_5915-saidas-svr2-q4.png).
