# 62 — Conserto dos scanners como projeto de extensão ou TCC

## Resumo
1. Desde 2018 toda graduação no Brasil precisa ter pelo menos 10% da carga horária em extensão. Os cursos **precisam** de parceiros externos com problemas reais. A CAMP tem um ótimo problema real.
2. A USP abriu agora (nov/2026) o programa APEX, que paga ações de extensão por 24 meses a partir de mar/2027. Quem inscreve é a unidade (ex.: Poli), de 4/jan a 3/fev/2027. A CAMP precisa de um professor que a inclua no plano da unidade **antes de janeiro**.
3. O IFSP tem edital de extensão aberto até 16/fev/2027 (até R$ 7.100 por projeto). Também precisa de um servidor do IFSP como proponente.
4. Modelo pronto para copiar: o Museu de Computação do ICMC-USP restaura 125 calculadoras com curadoria da universidade e dinheiro de uma empresa.
5. Isso **não** resolve a bancada de segunda. Serve para os trabalhos longos (placa USB própria, emulador, captura do barramento), com prazo de semestre.

## Achados

### Base legal: a extensão virou obrigatória
- **FATO**: a Resolução CNE/CES nº 7/2018, art. 4º, manda que as atividades de extensão sejam no mínimo 10% da carga horária dos cursos de graduação, dentro da matriz curricular. O cumprimento entra na avaliação do MEC/INEP. https://www.gov.br/mec/pt-br/cne/pdf/resolucoes-do-cne/ces/2018/rces007_18.pdf
- **FATO**: em São Paulo, a Deliberação CEE 216/2023 tornou essa extensão obrigatória nos currículos das universidades públicas estaduais (USP, Unicamp, Unesp). Fonte: Jornal da USP (link abaixo).
- **FATO**: entre os formatos aceitos está "prestação de serviços": atividades acadêmicas que atendem demandas de instituições públicas ou privadas e organizações comunitárias. Fonte: Jornal da USP (link abaixo).
- **DEDUÇÃO**: uma instituição cultural sem fins lucrativos, com acervo de arquitetura e um problema técnico documentado, encaixa bem nessa definição. Para o professor, a CAMP é uma solução, não um favor.

### USP: programa APEX (prazo curto)
- **FATO**: Chamada PRG/PRCEU nº 01/2026 (APEX), sem concorrência entre si. Cada unidade (Poli, IME, ICMC, EESC, FAU...) monta um plano (PIACE) com um docente coordenador. Envio de 4/jan a 3/fev/2027; resultado final em 26/fev; execução de 1º/mar/2027 a 28/fev/2029. Planos que juntam mais de uma unidade são incentivados. https://jornal.usp.br/cadernodecultura/usp-lanca-chamada-para-financiar-e-consolidar-a-curricularizacao-da-extensao-nos-cursos-de-graduacao/ (chamada completa: https://prceu.usp.br/editais-e-chamadas/chamada-prg-prceu-n-01-2026-apoio-institucional-a-curricularizacao-da-extensao-nos-cursos-de-graduacao-da-universidade-d)
- **FATO**: as horas aparecem no histórico do aluno com a sigla "EXT" (sistemas Júpiter e Apolo). Mesma fonte.
- **DEDUÇÃO**: um plano entre a Poli (eletrônica) e a FAU (arquitetura e acervo) tem cara de "interunidades" e conversa direto com a missão da CAMP.
- **NÃO VERIFICADO**: o valor por unidade e se parceiros externos precisam assinar algo na inscrição. Ler o item da chamada completa antes de falar com o professor.
- **FATO**: o curso de Engenharia Eletrônica e de Sistemas Computacionais da Poli tem Projeto de Formatura no 5º ano e linhas como Sistemas Embarcados e Processamento de Sinais. https://www.poli.usp.br/wp-content/uploads/2026/03/PPC-ESC-2027-V1.pdf
- **NÃO VERIFICADO**: se a Poli aceita tema de formatura proposto por instituição de fora. O PPC de Automação diz que a interação com profissionais externos é incentivada, mas não detalha (só vi trecho).

### IFSP (curso técnico e superior, federal)
- **FATO**: editais IFSP nº 47/2026 (extensão) e nº 48/2026 (cultura), inscrições de 2/dez/2026 a 16/fev/2027, até 35 projetos, até R$ 7.100 cada. Exigem participação de alunos e ligação com pelo menos um ODS da ONU. https://ifsp.edu.br/index.php/ultimas-noticias/6287-ifsp-lanca-editais-de-fomento-a-extensao-para-2027-inscricoes-abertas
- **FATO**: no campus São Paulo, o projeto deve ser montado entre servidores, alunos e membros da comunidade externa. https://spo.ifsp.edu.br/acoes-de-extensao?id=248
- **FATO**: outro campus do IFSP (Campos do Jordão) tem um "Formulário de Intenção de Demandas e Propostas Externas". https://www.ifspcjo.edu.br/pagina-inicial-bloco-de-destaques/2678-formulario-de-intencao-de-demandas-e-propostas-externas
- **NÃO VERIFICADO**: se o campus São Paulo (Canindé) tem formulário igual, e quais cursos de eletrônica estão ativos lá hoje.

### Modelo que já existe: museu + universidade + empresa
- **FATO**: o Museu de Computação Odelar Leite Linhares (ICMC-USP, São Carlos) está restaurando cerca de 125 calculadoras mecânicas. A curadoria é da universidade, o restauro é feito por um restaurador de fora e o dinheiro vem de uma empresa de software (Opus Software). O trabalho é feito em lotes, por prioridade, com registro de cada intervenção. A empresa disse que pesou o fato de a universidade chegar com "escopo definido". https://jornal.usp.br/universidade/museu-da-usp-restaura-mais-de-100-calculadoras-mecanicas-e-preserva-historia-das-tecnologias-de-calculo/
- **DEDUÇÃO**: o modelo vale ao contrário para a CAMP: a CAMP faz a curadoria e o escopo (os relatórios 01–61 já são isso), a universidade entra com alunos e laboratório, e uma empresa patrocina peças e bolsas. O museu do ICMC também é um contato natural para trocar experiência (contato público: museu@icmc.usp.br; **não contatei**).

### Temas que cabem num semestre (IDEIA, ligados aos relatórios)
| Tema para aluno | Curso | Relatório | Por que serve |
|---|---|---|---|
| Captura do barramento SUC↔IMDB com analisador lógico | Eng. Elétrica/Computação | 39 | Trabalho de medição, sem risco de gravar nada |
| Placa USB/Ethernet que substitui a IMDB01 | Eng. Computação (formatura) | 40 | Projeto completo de sistema embarcado, cara de TCC |
| Emulador do 386EX com o firmware 6G | Computação | 75 | Só software, sem tocar no scanner |
| Placa adaptadora ATX aberta | Técnico em eletrônica | 44 | Curto, com resultado físico e publicável |
| Sinais da câmera CBE no cabo J13 | Eng. Elétrica | 55 | Pesquisa, sem prazo |
| Fluxo de digitalização e metadados do acervo | Arquitetura/Biblioteconomia | — | Lado "acervo" para plano interunidades |

### Cuidados (DEDUÇÃO)
- O firmware é do fabricante e não pode ir para TCC público nem para repositório da universidade (regra 5). O termo de parceria precisa dizer isso: o aluno usa na CAMP, publica só resultados e métodos.
- Número de série e arquivos da Contex/HP fora de qualquer texto publicado.
- Aluno não mexe no que está na lista proibida do relatório 15 (câmeras, DIP, apagar parâmetros, testes que gravam).
- Calendário: dezembro e janeiro são férias. O primeiro semestre de 2027 começa por volta de março. Nada disso ajuda antes disso.
- Dependência: projeto de aluno acaba quando o aluno se forma. Exigir documentação no repositório da CAMP a cada etapa.

## O que isso muda para a CAMP
1. **Esta semana (antes do recesso)**: escrever uma página de "proposta de parceria" com o problema, o que já foi feito, os temas da tabela acima e as regras de sigilo do firmware. Uma página, sem jargão.
2. **Até ~20/dez**: achar **um** professor na Poli (eletrônica/computação) ou na FAU que coordene o plano da sua unidade no APEX e queira incluir a CAMP. Caminho mais curto: o Serviço de Cultura e Extensão da Poli (https://www.poli.usp.br/en/gestao-e-administracao/assistencia-tecnica-de-pesquisa-cultura-e-extensao/servico-de-cultura-e-extensao/) e contatos que a CAMP já tenha na FAU. Prazo da unidade: 3/fev/2027.
3. **Em paralelo, até 16/fev/2027**: mesma página para o IFSP campus São Paulo (área de eletrônica), pedindo um servidor proponente no edital 47/2026.
4. **Patrocínio**: com a parceria acertada, usar o modelo ICMC + Opus para pedir a uma empresa (de tecnologia, ou escritório de arquitetura que use plotter) dinheiro para peças e bolsas. Ver relatório 63 para editais.
5. **Primeiro teste barato**: ler a chamada completa do APEX (PDF da PRCEU) e confirmar se o parceiro externo precisa de carta de anuência ou termo assinado na inscrição. Se precisar, preparar a carta já com o CNPJ da CAMP.

## Fontes
- Resolução CNE/CES 7/2018: https://www.gov.br/mec/pt-br/cne/pdf/resolucoes-do-cne/ces/2018/rces007_18.pdf
- Jornal da USP, APEX (11/nov/2026): https://jornal.usp.br/cadernodecultura/usp-lanca-chamada-para-financiar-e-consolidar-a-curricularizacao-da-extensao-nos-cursos-de-graduacao/
- Chamada APEX completa (PRCEU): https://prceu.usp.br/editais-e-chamadas/chamada-prg-prceu-n-01-2026-apoio-institucional-a-curricularizacao-da-extensao-nos-cursos-de-graduacao-da-universidade-d (não lida por inteiro)
- PPC Eng. Eletrônica e Sistemas Computacionais, Poli 2027: https://www.poli.usp.br/wp-content/uploads/2026/03/PPC-ESC-2027-V1.pdf
- Jornal da USP, calculadoras do Museu de Computação (16/set/2026): https://jornal.usp.br/universidade/museu-da-usp-restaura-mais-de-100-calculadoras-mecanicas-e-preserva-historia-das-tecnologias-de-calculo/
- IFSP, editais de extensão 2027: https://ifsp.edu.br/index.php/ultimas-noticias/6287-ifsp-lanca-editais-de-fomento-a-extensao-para-2027-inscricoes-abertas
- IFSP campus São Paulo, projetos de extensão: https://spo.ifsp.edu.br/acoes-de-extensao?id=248
- IFSP Campos do Jordão, formulário de demandas externas: https://www.ifspcjo.edu.br/pagina-inicial-bloco-de-destaques/2678-formulario-de-intencao-de-demandas-e-propostas-externas
- Serviço de Cultura e Extensão da Poli: https://www.poli.usp.br/en/gestao-e-administracao/assistencia-tecnica-de-pesquisa-cultura-e-extensao/servico-de-cultura-e-extensao/
