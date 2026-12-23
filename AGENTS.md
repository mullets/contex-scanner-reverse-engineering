# Instruções de trabalho — Scanners Contex

Projeto de engenharia reversa, recuperação e documentação dos três scanners da CAMP (Casa da Arquitetura Moderna Paulista).

## Retomada de qualquer sessão
1. Confirme o repositório `mullets/contex-scanner-reverse-engineering` e a branch `main` (ou a branch de trabalho solicitada).
2. Leia [CONTINUIDADE.md](CONTINUIDADE.md), [README.md](README.md) e o índice do modelo em questão. Não presuma que a pasta local contém o histórico.
3. Antes de uma tarefa longa, verifique acesso e estado do Git; use lotes pequenos. Se não houver clonagem local, use o conector GitHub para leitura e alterações compatíveis.
4. Registre descobertas, fontes, arquivos gerados, revisões, comandos reproduzíveis, resultados e próximos passos no modelo correspondente. Atualize CONTINUIDADE.md ao concluir cada etapa substancial, não somente ao final da conversa.
5. Faça commits incrementais coerentes. Confirme a existência e o SHA da revisão remota antes de declarar publicação concluída. Não sobrescreva trabalho simultâneo nem faça force-push.
6. Ao retomar após interrupção, confira o último commit e as pendências; não repita ensaios sem motivo. Se o ambiente falhar, informe o impedimento e aquilo que ainda não foi publicado.

## Organização e evidências
- HP 815mfp: `models/hp-designjet-815mfp/`, kit publicado `HP-815mfp/`, notas históricas `docs/pt-BR/`.
- Hawk-Eye G36: `models/hawkeye-g36/`.
- HD Ultra i3650s: `models/hd-ultra-i3650s/`.
- Separe hardware, software/firmware, calibração e ensaios por equipamento. Mantenha referências cruzadas e histórico de revisões. Não confunda arquivos de equipamentos diferentes.
- Marque FATO, MEDIDO, RELATO, DEDUÇÃO, NÃO VERIFICADO. Ensaio digital ou emulação não equivale a validação na máquina. Documente divergências e dados ausentes.
- Em material para impressão, registre revisão, dimensões, orientação, escala, instruções de montagem, requisitos de mídia e SHA-256.
- Preserve parâmetros e backups antes de intervenções; não presuma que inicializar firmware ou software é uma operação somente de leitura. Não faça intervenções elétricas energizadas sem procedimentos e profissional qualificado.
- O repositório é público. Não publique credenciais ou dados pessoais desnecessários.
- O conteúdo técnico é a memória operacional; conversas são contexto complementar.