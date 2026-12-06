# Regras comuns para os agentes da noite (5→6/dez/2026)

Contexto: Rafael D'Andrea, CAMP (instituição sem fins lucrativos, São Paulo), recupera scanners Contex.
- Principal: HP Designjet 815mfp = Contex GB67M (família Tx, parente Chroma/Crystal Tx 40), placa principal SUCF01 (CPU 386EX), placa de interface IMDB01 (FireWire TI TSB43AA82, posições IC3 ~100 terminais e J5 ~50 furos VAZIAS, provável SCSI da IMDA), câmeras CBE/CBF, fonte Mean Well PPQ-1003D (FAN4803, fim de linha 2017), firmware 6G_1094.
- Defeitos: (1) desde sempre Code 10 no Windows (PC com controlador FireWire VIA VT6306; no iMac branco com FireWire TI o scanner aparece na lista); (2) de repente parou de ligar; só liga reconectando o conector de energia da placa principal (J18), às vezes várias vezes. Duas placas principais testadas; fonte original já foi a técnico sem efeito; com fonte ATX liga sempre. Erro de câmera que aparece no scandump é artefato (aparece até com o scanner desligado).
- Outros scanners: Hawk-Eye G36 (= Vidar Nova 36e, código HC68A), mesmo problema de partida (reconectar o conector) e mesmo erro de câmera; HD Ultra i3650 sem folha de calibração (Contex mandou comprar um novo, ~US$ 50 mil).
- Repositório local com tudo: /home/claude/repo (leia o que for útil: research/, docs/pt-BR/, design/psu-v2/, analysis/). Firmware (arquivo do fabricante, NUNCA publicar): /home/claude/fw.

Regras:
1. Escreva TUDO em português do Brasil, frases curtas, sem jargão desnecessário.
2. Separe sempre **FATO** (com link ou arquivo/página) de **DEDUÇÃO** e de **NÃO VERIFICADO**. Nada de inventar números, peças ou pinagens.
3. Só leitura e pesquisa: NÃO faça login, NÃO preencha formulários, NÃO compre, NÃO mande mensagens/e-mails, NÃO poste em fórum, NÃO mexa no Trello nem no git, NÃO escreva em /home/claude/repo.
4. Não reproduza trechos longos de páginas (no máximo uma citação curta por fonte); resuma com suas palavras.
5. Nunca publique número de série nem arquivos do fabricante.
6. Compras, quando citar: só lojas no Brasil (PCBWay é aceito).
7. Entregue um único arquivo em /home/claude/agents/noite/NN-tema.md (o nome está no seu pedido), com: Resumo (5 linhas no máximo), Achados (FATO/DEDUÇÃO com fontes), O que isso muda para a CAMP (ações concretas), Fontes.
8. Se o tema não render nada útil, diga isso claramente em vez de encher linguiça.
