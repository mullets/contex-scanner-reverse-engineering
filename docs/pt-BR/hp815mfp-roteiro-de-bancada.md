# HP Designjet 815mfp — roteiro de bancada atualizado

Atualizado em 7/dez/2026 após os logs de console. Roteiro detalhado: [alimentação e chipset FireWire](hp815mfp-firewire-alimentacao-2026-12-07.md). [Estado deixado na bancada](hp815mfp-resumo-2026-12-07.md). Nenhuma etapa abaixo foi executada por esta revisão documental.

1. Preservar backups e identificação do conjunto. Manter painel original e DIPs. O boot pode regravar PMB automaticamente; captura textual não substitui backup completo.
2. Com tudo desligado, inspecionar conectores, oxidação e retornos; mapear pontos locais da IMDB antes de medir pinos do chip.
3. Medir fonte → J18 → entrada/local da IMDB. Separar queda no positivo e no retorno. Capturar partida e, com pontos identificados, núcleo local e resets.
4. Usar o DSO152 para subida/queda lenta: é de um canal e 200 kHz. Não inferir sequência simultânea de capturas separadas nem excluir ruído rápido com tela limpa. Clock e sinais FireWire exigem outro equipamento.
5. Comparar PPQ → referência conferida sob carga → PPQ, sem alterar placas/cabos/host/firmware. A fonte DC-DC proposta precisa de revisão de proteção antes de conectar ao scanner. Não paralelar fonte externa na IMDB.
6. Capturar console e diagnóstico do host na mesma tentativa. Login/INQUIRY bem-sucedidos demonstram transporte básico naquela condição; não certificam scanner inteiro. Ausência de login no console não prova ausência de transmissão no host.
7. Conferir ROM completa do host offline e preservar a hipótese do CRC sem regravar firmware. Só depois tratar câmera A, referência branca e calibração como frente separada.

Preencher a [matriz](../../research/firewire/matriz-bancada.csv), incluindo resultados negativos e limites de instrumento. Só medir secundário e pontos GND confirmados. Não seguir o procedimento antigo de descarga do primário: esta tarefa não requer intervenção no primário. Nada de reencaixar alimentação energizada, trocar câmeras de slot, sondar pares diferenciais com garra de terra ou forçar reset manualmente.

O roteiro anterior de 5–6/dez permanece no histórico git. Foi substituído porque pressupunha instrumento de quatro canais, preservava conclusões anteriores aos logs de hoje e sugeria intervenções incompatíveis com a configuração ainda não mapeada.
