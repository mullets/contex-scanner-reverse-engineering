# Continuidade do projeto Scanners Contex

**Atualização inicial: 23/12/2026.** Índice operacional para retomar qualquer sessão sem depender da memória da conversa. Leia também [AGENTS.md](AGENTS.md).

## Fonte principal

Repositório: https://github.com/mullets/contex-scanner-reverse-engineering — branch `main`.
Diretório local é descartável: se estiver vazio, recupere do GitHub. O inventário remoto anterior a este registro continha 2474 arquivos, 2736 entradas ao todo (árvore 2c5274ad06007dbca1403a53b11690e3c2fbf9b6, sem truncamento). Os arquivos existentes não foram movidos ou excluídos na criação deste registro.

## Situação por equipamento

| Modelo | Hardware / software | Calibração | Próximo marco |
|---|---|---|---|
| HP Designjet 815mfp | [índice do modelo](models/hp-designjet-815mfp/) · [histórico](docs/pt-BR/estado-atual.md) · [FireWire Código 10](docs/pt-BR/firewire-codigo-10-como-resolvemos.md) | [kit M03, R03, R01 e R24 PT/EN](HP-815mfp/) | Conciliar estado real da bancada com registros históricos; verificar ajuste óptico e carta física |
| Hawk-Eye G36 / HC68A | [índice](models/hawkeye-g36/README.md) · [hardware](models/hawkeye-g36/01-hardware.md) · [software](models/hawkeye-g36/02-software.md) · [diário](models/hawkeye-g36/registro-de-testes.md) | [calibração](models/hawkeye-g36/03-calibracao.md) | Consolidar o material recente, incluindo R08, fotos e testes; identificar chicote 6833A106 e diagnosticar alimentação/câmera |
| HD Ultra i3650s | [índice do modelo](models/hd-ultra-i3650s/) | [R08 com seta](models/hd-ultra-i3650s/R08/) · [ensaios](models/hd-ultra-i3650s/R08/ensaios/) | Validar impressão física e procedimento no aparelho; registrar resultados |

### Constatações verificadas no remoto

- HP: o README registra solução do Código 10 em XP utilizando uma cópia modificada de driver para S100. As cartas R24/R03/R01 e manual M03 estão listadas no kit. A calibração física não está comprovada pelo kit.
- Hawk: o registro documenta USB reconhecida e erros 100-40076 e 100-40035. A pasta do modelo contém 9 arquivos, e a árvore consultada não contém uma revisão R08 nessa pasta. Não afirmar que a R08 do Hawk está publicada. A R08 do HD Ultra é outro material.
- HD Ultra: o README da R08 descreve uma folha de 1.105 × 593 mm, escala 100%, seta central, ensaios digitais repetidos e validação física pendente.

## Pendências de continuidade

- [ ] Recuperar e inventariar as últimas entregas do Hawk G36 (R08, Teste 9, pacote ZIP, imagens, documentação); comparar SHA-256 e publicar aquilo que realmente falta.
- [ ] Consolidar a organização de hardware, software e calibrações dos três modelos sem perder conteúdo nem quebrar links.
- [ ] Atualizar README principal e índices por modelo após o inventário.
- [ ] Registrar testes físicos de impressão/calibração quando realizados, separadamente de simulações.
- [ ] Ao final de cada etapa, indicar commit remoto, arquivos, evidências, estado e próximo passo.

## Registro de retomadas

| Data | Etapa concluída | Próxima ação |
|---|---|---|
| 2026-12-23 | Acesso GitHub e árvore remota conferidos; criado protocolo de retomada. Nenhum arquivo técnico foi removido. | Recuperar o pacote R08 do Hawk e reconciliar o inventário com o remoto. |

### Modelo para novas entradas

- Data e responsável:
- Equipamento / revisão:
- Objetivo e alterações (caminhos):
- Teste / método / evidências:
- Resultado e limitações:
- Commit remoto verificado:
- Próximo passo:
