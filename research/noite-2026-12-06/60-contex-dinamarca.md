# 60 — Contex na Dinamarca: pessoas, empresa, arquivos e documentos públicos

## Resumo
- A Contex nasceu da Zeuthen & Aagaard (1923). O nome Contex A/S vem de 1989. Desde 2013 é marca da Global Scanning, que fica em Allerød.
- Não achei nenhum documento técnico interno público (esquema, manual de bancada) vindo da Dinamarca. Também não achei fórum ou grupo dinamarquês sobre os scanners.
- A melhor fonte pública "de dentro" são as **patentes** da Contex: são cerca de 20, de 1989 a 2025, todas com o nome dos inventores. Elas explicam o processamento de imagem e a calibração. Não falam de fonte, partida nem FireWire.
- Os arquivos públicos dinamarqueses (arkiv.dk) só têm fotos de fábrica e de calculadoras. Não há nada técnico.
- Para os dois defeitos do 815mfp (partida e Code 10), este tema **não ajuda direto**. Pode ajudar, de leve, no tema da calibração do HD Ultra.

## Achados

### Empresa e dono atual
- **FATO.** A linha do tempo da própria Contex diz o seguinte. A empresa começou em 1923 como Zeuthen & Aagaard. Desenvolve scanners modulares desde 1986 e lançou o primeiro scanner colorido em 1996. Comprou a Ideal Scanners em 2007 e virou marca da Global Scanning A/S em 2013. Projeto e engenharia continuam em Allerød. https://contex.com/insights/contex-100-years-of-inventions
- **FATO.** O nome legal é Global Scanning Denmark A/S (CVR 12759282), Svanevang 2, 3450 Allerød. "CONTEX A/S" consta como nome secundário. https://contex.com/wp-content/uploads/2020/02/Globalscanning-Denmark-business-license.pdf · https://cvrapi.dk/virksomhed/dk/global-scanning-denmark-as/12759282
- **FATO.** Hoje o grupo tem três marcas: Contex, Colortrac (scanners mais baratos, origem no Reino Unido) e Scan Dimension (3D). https://www.globalscanning.com/
- **FATO.** No relatório do 1º semestre de 2016, a holding Global Scanning A/S aparece como dona da parte dinamarquesa e da parte do Reino Unido. O mesmo relatório cita a mudança da produção da Dinamarca para a China. https://mb.cision.com/Public/14329/2062727/a08932e9e6ff80cd.pdf
- **FATO.** O balanço de 2024 da Global Scanning Denmark mostra receita de cerca de US$ 18 milhões e diz que a empresa mantém pesquisa e desenvolvimento em Allerød. https://regnskaber.cvrapi.dk/28295721/amNsb3VkczovLzAzLzAzLzMwLzc5L2Y2LzZjM2MtNDE3YS04YjQyLWYyNWI2MjZlYmMyOA.pdf
- **DEDUÇÃO.** É uma empresa pequena e a produção foi para a China. Por isso, quem conhece por dentro a família Tx (anos 2000) deve estar quase toda aposentada ou fora da empresa. É pouco provável que exista hoje um "departamento de legado".

### Patentes (o único material técnico público "de dentro")
- **FATO.** Na base da USPTO há cerca de 20 famílias de patentes no nome da Contex A/S ou da Global Scanning Denmark. Busca: https://ppubs.uspto.gov/pubwebapp/external.html?q=%28Contex%29.as.&db=US-PGPUB%2CUSPAT%2CUSOCR
- **FATO.** Estas são da época anterior à família Tx ou contemporâneas dela:
  - US 5117295 (1989): leitura com vários sensores de linha multiplexados. Inventor: Asbjørn Smitt. https://patents.google.com/patent/US5117295A
  - US 6034795 (1998): scanner colorido de alta precisão, com linhas R/G/B alinhadas por atraso e interpolação depois do conversor A/D. Inventor: Asbjørn Smitt. https://patents.google.com/patent/US6034795A
  - US 6295383 (1998): correção de intensidade, ou seja, normalização de branco e preto. Inventores: Asbjørn Smitt, Michael Rindsig e Jørgen Rasmussen. https://patents.google.com/patent/US6295383B1
- **FATO.** Estas são da época HD Ultra (pedidos de 2008 a 2011):
  - US 9398173: calibração em duas dimensões do alinhamento entre câmeras.
  - US 9118785: compensação das diferenças de perfil entre sensores.
  - US 9237252: casamento de intensidade entre sensores.
  - US 8686336: medição e compensação da luz.

  Inventores citados: Gerard Verhaegh, Lars Errebo Larsen, Nis Engholm, Troels Pedersen e Jens Kærgaard Nielsen. Mesma busca da USPTO acima.
- **DEDUÇÃO.** As patentes de 2008 a 2011 descrevem o que a folha de calibração do HD Ultra mede: alinhamento entre câmeras, perfil e intensidade. Isso ajuda a julgar se um alvo IT8 comprado (relatórios 51 e 52) substitui a folha original, ou se a folha tem marcas de alinhamento que o IT8 não tem.
- **NÃO VERIFICADO.** Não li o texto completo de US 9398173. Falta confirmar se ele descreve um padrão impresso de alinhamento parecido com a folha Contex.

### Arquivos, fóruns e pessoas na Dinamarca
- **FATO.** O portal arkiv.dk dá 17 resultados para "Contex". São fotos da fábrica de Svendborg (Zeuthen & Aagaard, 1974–2001), um incêndio em Birkerød (1975) e calculadoras em museu. Não há nada sobre scanners nem documento técnico. https://arkiv.dk/soeg?searchString=Contex
- **FATO.** Busquei em dinamarquês e em inglês: Ingeniøren (ing.dk), trabalhos de conclusão de curso (DTU) e textos de ex-engenheiros. Nada apareceu.
- **DEDUÇÃO.** As únicas "pessoas" identificáveis de forma pública e legítima são os inventores das patentes. Os nomes da época Tx (Smitt, Rindsig, Rasmussen) são os que mais têm a ver com o 815mfp. Não procurei perfis pessoais e não recomendo contato frio. Pela regra, só identifiquei.

## O que isso muda para a CAMP
1. **Não gastar mais tempo** procurando documento interno da Contex na Dinamarca. O que é público já está no repositório (manuais FSG/MTM/001, FSH/TSG/001 e manual de serviço HP; ver relatórios 13 e 21).
2. **Usar as patentes como material de estudo grátis e legal.** Licença CC BY 4.0 via Google Patents, então dá para citar e resumir. Ações:
   - ler US 9398173 e US 9118785 antes de comprar alvo IT8 para o HD Ultra;
   - ler US 6295383 para entender a calibração branco/preto da família Tx.
   - Primeiro teste barato: ler a seção "Detailed description" de US 9398173 (cerca de 30 min) e ver se ela descreve marcas de alinhamento na folha.
3. **Canal oficial, se um dia for pedir algo** (fica para o tema 76, contex-api-modern): o certo é passar pelo escritório das Américas (relatório 18), e não pela Dinamarca. Um pedido institucional formal, por exemplo "documentação de produto descontinuado para acervo sem fins lucrativos", tem mais chance do que procurar ex-funcionários.
4. **IDEIA, sem prova.** Os inventores de 1989–1998 são, provavelmente, os autores da arquitetura das câmeras Tx. Se um dia houver um contato institucional (embaixada da Dinamarca, tema 63), dá para perguntar se alguém da antiga equipe aceitaria responder perguntas de preservação. Isso depende de decisão do Rafael. Nada foi feito.

## Fontes
- Contex, 100 anos: https://contex.com/insights/contex-100-years-of-inventions
- Registro dinamarquês (Global Scanning Denmark A/S / CONTEX A/S): https://contex.com/wp-content/uploads/2020/02/Globalscanning-Denmark-business-license.pdf
- CVR / balanços: https://cvrapi.dk/virksomhed/dk/global-scanning-denmark-as/12759282
- Balanço 2024: https://regnskaber.cvrapi.dk/28295721/amNsb3VkczovLzAzLzAzLzMwLzc5L2Y2LzZjM2MtNDE3YS04YjQyLWYyNWI2MjZlYmMyOA.pdf
- Relatório semestral 2016 da Global Scanning: https://mb.cision.com/Public/14329/2062727/a08932e9e6ff80cd.pdf
- Marcas do grupo: https://www.globalscanning.com/
- Patentes, busca na USPTO: https://ppubs.uspto.gov/pubwebapp/external.html?q=%28Contex%29.as.&db=US-PGPUB%2CUSPAT%2CUSOCR
- US 5117295, US 6034795, US 6295383 (Google Patents, dados CC BY 4.0 — IFI CLAIMS/Google)
- arkiv.dk: https://arkiv.dk/soeg?searchString=Contex
