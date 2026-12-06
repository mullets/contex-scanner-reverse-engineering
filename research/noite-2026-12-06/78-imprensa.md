# 78 — A história como pauta de imprensa (press-story)

Pesquisa feita em 06/12/2026, de madrugada. Só leitura: ninguém contatado, nada enviado, nada publicado.

Rótulos: **FATO** (com fonte), **DEDUÇÃO** (raciocínio meu), **IDEIA** (sem prova, com o primeiro teste barato), **NÃO VERIFICADO**.

## Resumo

- A história tem três ganchos fortes: **acervo de arquitetura moderna em risco**, **direito ao reparo** (o PL 805/2024 está andando no Senado) e **engenharia reversa com IA feita por uma instituição sem verba**.
- O veículo com mais chance é o **Hackaday** (blog): ele pede exatamente esse tipo de projeto, aceita trabalho inacabado e recusa press release. A página no hackaday.io já está em rascunho.
- No Brasil, os canais públicos de pauta existem e são simples: **Folha** (formulário "Envie sua notícia"), **Olhar Digital** (Fale Conosco → Redação), **Vitruvius** (e-mail das revistas). Ninguém garante publicação.
- **Imprensa não conserta o scanner.** Ela serve para dois fins: achar **doador de scanner/placa** (relatório 64) e dar **visibilidade para captação** (relatório 63). Sem um pedido concreto no fim da matéria, ela não rende nada.
- Melhor momento: **depois** do primeiro resultado de bancada (ex.: partida com a solução barata funcionando), não agora.

## Achados

### 1. Hackaday (blog, inglês): o encaixe mais natural

| Achado | Tipo | Fonte |
|---|---|---|
| O Hackaday tem uma "Tips Line" pública para sugerir projetos, inclusive o próprio | FATO | https://hackaday.com/submit-a-tip/ |
| O guia da Tips Line diz que o projeto não precisa estar polido nem completo; só a descrição precisa estar completa. Pede: o que é, por que começou, o que usou, como funciona, **o que não funcionou** e o que faria diferente | FATO | https://hackaday.com/2014/04/03/some-tips-about-tips/ |
| O mesmo guia recomenda título claro e direto, fotos e links, e documentar no hackaday.io. Diz que press release é descartado ("Don't send us those") | FATO | idem |
| Há colunas temáticas; a sugestão pode ir com o nome da coluna no título (ex.: "Fail of the Week", "Retrotechtacular") | FATO (guia de 2014; se as colunas ainda existem hoje: NÃO VERIFICADO) | idem |
| Precedente: em 26/08/2025 o Hackaday publicou "Battery Repair By Reverse Engineering", sobre um conserto por engenharia reversa (bateria Ryobi travada por firmware) | FATO | https://hackaday.com/2025/08/26/ |
| Em 24/09/2026 publicou um texto sobre reconstruir firmware a partir de leituras SPI | FATO (só título e trecho vistos) | https://hackaday.com/2026/09/24/reconstructing-device-firmware-from-spi-reads/ |
| O rascunho da página do hackaday.io já existe no repositório, em inglês, e já conta a história (Code 10, partida, Contex sugerindo comprar um novo de ~US$ 50 mil) | FATO | `research/projetos-abertos/hackaday-pagina-rascunho.md` |
| O relatório 44 propõe publicar o adaptador ATX aberto no Hackaday.io/GitHub/PCBWay | FATO | `44-adaptador-atx-aberto.md` |

DEDUÇÃO: o Hackaday é o único veículo da lista que atinge **donos de 815mfp/4200/Contex Tx no mundo** (relatório 66) e quem tem placa IMDA parada (relatório 41). É o melhor canal para peças e conhecimento, não para dinheiro.

### 2. Imprensa brasileira: canais públicos de pauta

| Veículo | Canal público | Tipo | Fonte |
|---|---|---|---|
| Folha de S.Paulo | Formulário "Envie sua notícia / Dê uma sugestão de pauta" e também por WhatsApp (número na página) | FATO | https://www1.folha.uol.com.br/falecomafolha/ e https://www1.folha.uol.com.br/enviesuanoticia/ |
| Olhar Digital | Página Fale Conosco, item "Redação: sugestão de pautas" | FATO | https://olhardigital.com.br/fale-conosco/ |
| Canaltech | Repórteres publicam e-mail próprio na página de autor e dizem aceitar sugestão de pauta (ex.: página de Bruno De Blasi) | FATO (um exemplo) | https://canaltech.com.br/equipe/bruno-de-blasi/ |
| Vitruvius (portal de arquitetura, Romano Guerra) | Contato das revistas, inclusive a Drops (textos curtos), pelo e-mail revistas@vitruvius.com.br | FATO | https://vitruvius.com.br/revistas/norms |
| ArchDaily Brasil | Achei só chamadas de colaboradores e formulário de concursos/chamadas. Canal de pauta para instituição: NÃO VERIFICADO | NÃO VERIFICADO | https://www.archdaily.com/pt/1099332/chamada-para-submissoes-n-a-r-r-a-t-i-v-a-s |
| Tecmundo, Revista Projeto, AU, Casa Vogue, Jornal da USP, TV | Não pesquisei canal específico (economia de tempo) | — | — |

DEDUÇÃO sobre o ângulo de cada um:
- **Folha / jornais**: o ângulo é cidadania e patrimônio (acervo de arquitetura moderna paulista ameaçado; fabricante sem peça; instituição se vira). Combina com o tema "direito ao reparo".
- **Olhar Digital / Canaltech / Tecmundo**: o ângulo é tecnologia: "usaram IA para fazer engenharia reversa de um scanner de 20 anos".
- **Vitruvius / revistas de arquitetura**: o ângulo é o acervo (o que está sendo digitalizado, de quais arquitetos). O scanner entra como bastidor. Esse público tem escritórios que podem ter **plotter/scanner grande parado** (alvo do relatório 64).

### 3. Gancho de atualidade: direito ao reparo

| Achado | Tipo | Fonte |
|---|---|---|
| Em 06/05/2026 a Comissão de Ciência e Tecnologia do Senado aprovou o **PL 805/2024** (obsolescência programada e direito ao reparo). Ele seguiu para decisão terminativa na Comissão de Fiscalização e Controle (CTFC) | FATO | [Agência Senado](https://www12.senado.leg.br/noticias/materias/2026/05/06/proibicao-de-pratica-que-reduz-vida-util-de-produtos-avanca) |
| O texto obriga o fabricante a garantir peças, ferramentas **e manuais de reparo** por pelo menos 5 anos (até 20, conforme a categoria) | FATO | idem |
| Um post no Instagram diz que a CTFC também aprovou o projeto numa "quarta-feira (4)" | NÃO VERIFICADO (data e situação atual não conferidas) | resultado de busca, instagram.com/p/DfnShBmj3rg |

DEDUÇÃO: o PL não ajuda a CAMP diretamente. O 815mfp tem 20 anos e é equipamento profissional; o PL mexe no Código de Defesa do Consumidor. Mas ele dá ao jornalista um **motivo para publicar agora**. "Contex mandou comprar um novo de US$ 50 mil" é o exemplo concreto que o tema precisa.

### 4. O que pode dar errado

- **Tom contra a Contex/HP**: uma matéria que soe como denúncia fecha portas com a Global Scanning (relatórios 60 e 76). DEDUÇÃO: contar como fato ("o suporte acabou, então documentamos tudo em aberto"), sem adjetivo.
- **Firmware e número de série**: fotos para imprensa não podem mostrar etiqueta com série, e o firmware nunca vai junto (REGRAS 5).
- **"IA conserta scanner"**: exagero vira crítica no Hackaday, que tem leitores técnicos. DEDUÇÃO: dizer com honestidade o que a IA fez (pesquisa, leitura de firmware, revisão de esquema) e o que **ainda não funciona**. O próprio guia do Hackaday valoriza "o que não funcionou".
- **Matéria sem pedido**: se não houver um pedido claro ("doe seu scanner de grande formato parado", "procuramos placa IMDA"), a visibilidade se perde.
- **Chuva de contatos**: pode chegar oferta de técnico, de venda e de golpe. É preciso ter um e-mail ou formulário de triagem antes.

### 5. Canais próprios primeiro (IDEIA)

A CAMP já tem Instagram, LinkedIn e newsletter. IDEIA: testar a história primeiro nesses canais (um carrossel "como estamos salvando nossos scanners"). **Primeiro teste barato**: medir alcance e se aparece algum contato útil. O mesmo material vira o kit para a imprensa.

## O que isso muda para a CAMP (ações concretas, todas a decidir pelo Rafael)

1. **Esperar um resultado de bancada** (ex.: 20–30 partidas boas com a solução barata, relatório 44) antes de mandar qualquer pauta. Prazo sugerido: depois da bancada de segunda.
2. **Hackaday primeiro**: publicar a página do hackaday.io (o rascunho está pronto) e então mandar um tip curto, título claro (ex.: "Reviving an unsupported Contex/HP 815mfp wide-format scanner"), com fotos sem número de série, link do GitHub e a lista do que **não** funcionou. Custo zero.
3. **Montar um kit de imprensa de uma página** em português: 3 frases da história, 4 fotos boas (scanner, placa, prancha do acervo, bancada), números verificados, e **o pedido** (lista de modelos úteis do relatório 64/41). Sem press release no estilo de agência para o Hackaday.
4. **Uma pauta por veículo, com ângulo próprio**: Folha (patrimônio + direito ao reparo, PL 805/2024), Olhar Digital/Canaltech (IA + engenharia reversa), Vitruvius Drops (acervo de arquitetura moderna). Canais na tabela da seção 2.
5. **Ligar a matéria à captação**: guardar os links publicados para os editais e para o Rouanet (relatório 63). Matéria publicada costuma valer como "clipping" em prestação de contas e em propostas (DEDUÇÃO).
6. **Antes de enviar**: conferir a situação atual do PL 805/2024 no site do Senado (5 min) e ter um e-mail de triagem para respostas.

## Fontes

- Hackaday, Submit a Tip: https://hackaday.com/submit-a-tip/
- Hackaday, Some Tips About Tips (2014): https://hackaday.com/2014/04/03/some-tips-about-tips/
- Hackaday, 26/08/2025 (Battery Repair By Reverse Engineering): https://hackaday.com/2025/08/26/
- Hackaday, 24/09/2026: https://hackaday.com/2026/09/24/reconstructing-device-firmware-from-spi-reads/
- Folha, Fale com a Folha: https://www1.folha.uol.com.br/falecomafolha/ ; Envie sua notícia: https://www1.folha.uol.com.br/enviesuanoticia/
- Olhar Digital, Fale Conosco: https://olhardigital.com.br/fale-conosco/
- Canaltech, página de autor (exemplo): https://canaltech.com.br/equipe/bruno-de-blasi/
- Vitruvius, normas das revistas: https://vitruvius.com.br/revistas/norms
- Agência Senado, PL 805/2024 na CCT (06/05/2026): https://www12.senado.leg.br/noticias/materias/2026/05/06/proibicao-de-pratica-que-reduz-vida-util-de-produtos-avanca
- Repositório: `research/projetos-abertos/hackaday-pagina-rascunho.md`, `README.md`
- Relatórios desta pasta: 41, 44, 60, 63, 64, 66, 76
