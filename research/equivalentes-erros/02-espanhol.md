# Fontes em espanhol (Espanha e América Latina): HP Designjet 815mfp / scanner Contex

English version: [02-espanhol.en.md](02-espanhol.en.md)

## Resumo (pt-BR)

- **Oficina espanhola identificada:** é a **Electrónica Pascual (Madri)**. Ela publicou um único post sobre o assunto: "Reparar Fuente PPQ-1003-R4", de 4/6/2013. O post traz quatro PPQ-1003-R4 de HP 815mfp na bancada ao mesmo tempo. Não tem preço, não diz que peças foram trocadas, não tem comentários e não cita outros modelos HP/Contex. O site não publica tabela de preços. A frase "partida aleatória/temperatura" já era conhecida. O que é novo vem abaixo.
- **A "ficha técnica" que a oficina publicou (recuperada do Wayback) é a tabela genérica da Mean Well PPQ-1003A/B, não a da variante D/R4.** Pontos úteis dela: no CH2 (5 V) a **carga mínima é 2 A**; o tempo de subida é **800 ms**; a **OVP** dispara em CH1 3,6–4,3 V e CH2 5,75–6,75 V, **desliga a saída e só volta ao religar a rede**; a sobrecarga tem limitação de corrente e se recupera sozinha. Dedução: o BT169D da nossa placa combina com essa trava de OVP. Vale medir se o portão do BT169D dispara numa partida que falha.
- **Peça doadora mais barata / segundo número HP:** um anúncio no eBay.es vende uma **PPQ-1003-R4 "also designated Q1277-60090"**, tirada de uma **HP DesignJet 820mfp** (usada, 63 CAD ≈ 41 EUR, vendedor no Canadá). Se o número estiver certo, o grupo de doadores vai além do 815mfp/4200/cc800ps e inclui a 820mfp e, possivelmente, a família Q1277 (scanner 4500). É alegação do vendedor; não confirmei.
- **No mesmo eBay.es:** a LPS vende a fonte **Q1278-60072 recondicionada e testada por 89,06 USD** (2 em estoque), além de driver board Q1261-60011 e camera board Q1261-60013.
- **Relato muito parecido com o Erro 1 (Yoreparo):** um 815mfp que "não inicializa". O LED 2 da driver board acende. **Trocaram a driver board e nada mudou.** O LED verde da fonte **só acende quando se desconectam as tensões que vão da power board para a driver board**. A placa principal fica com L1, L2 e L3 acesos. Ninguém respondeu. Isso reforça que a fonte cai sob carga ou na sequência de partida.
- **Manual de serviço HP traduzido por máquina para espanhol (Scribd):** tem fluxograma "El sistema no enciende" com fonte e driver board como suspeitos, erro de sistema **100-40084 = "fuente de alimentación de modo conmutado"**, tabela de LEDs com **"Error en la placa de interfaz"**, e o caso "No se encontró ningún escáner" leva a trocar o cabo e depois a placa de interface. Também lista o código 60-xxx. O texto está embaralhado; serve como pista, não como procedimento.
- **Contato oficial Contex na Espanha:** a Cadtec Gran Formato se apresenta como importador e serviço técnico oficial da Contex. O site não diz se atende modelos FireWire antigos.
- **Erro 2 (Código 10):** **não achei nada em espanhol** específico de Contex/HP com FireWire. Só páginas genéricas de "Código 10".
- **Sem resultado:** Forosdeelectronica, Todoexpertos, Taringa, YouTube em espanhol e "Vidar Atlas" em espanhol. O Mercado Libre bloqueou o acesso com tela de login, então só tenho trechos de busca.

---

Escopo: web em espanhol (Espanha e América Latina): fóruns, oficinas, marketplaces, YouTube. Data da pesquisa: 2026-12-05.
Rótulos: **FATO** = li na página ou no documento. **RELATO** = caso contado em fórum, que eu li. **NÃO VERIFICADO** = só trecho de busca, ou dedução minha (marcada "dedução").

## Defeito 1: partida da fonte

### A oficina espanhola: Electrónica Pascual (Madri)

- **FATO:** A oficina é a Electrónica Pascual (Electrónica J.F. Pascual), Paseo Imperial, Madri. Ela conserta equipamentos de laboratório, industriais e de telecomunicações, e sua lista de marcas inclui HP/Agilent. A página de manutenção não publica preços. Diz apenas que os preços são "inferiores a los que les ofrecen los servicios de mantenimiento oficiales" (inferiores aos oferecidos pelos serviços de manutenção oficiais). Contato informado lá: tel. 91 564 11 01 / 630 675 310, info@electronicapascual.com. Fonte: https://www.electronicapascual.com/ma/mantenimiento.htm
- **FATO:** O único post sobre esta fonte é "Reparar Fuente PPQ-1003-R4", de 4 de junho de 2013, arquivado em Breves e Mantenimiento. Texto completo: mostra imagens do conserto de fontes chaveadas de quatro saídas **PPQ-1003-R4** "que se usan en equipos HP 815mfp" (que são usadas em equipamentos HP 815mfp), descritos como scanners de grande formato. Lista como defeitos mais frequentes "No encienden, no dan correctamente las tensiones de salida, encendido aleatorio o dependiente de la temperatura" (não ligam, não dão corretamente as tensões de saída, partida aleatória ou dependente da temperatura). As fotos têm as legendas "Cuatro fuentes en el banco de trabajo" (quatro fontes na bancada) e "Vista superior e inferior de la fuente PPQ-1003-R4" (vista superior e inferior da fonte PPQ-1003-R4). **O post não cita peças, método de conserto nem preço.** Fonte: https://electronicapascual.com/blog/?p=2133
- **FATO:** O post não tem comentários. O feed RSS de comentários não tem itens. Fonte: http://electronicapascual.com/blog/?feed=rss2&p=2133
- **FATO:** As imagens estavam numa pasta pública antiga do Dropbox que hoje não existe mais. O Wayback Machine guardou a imagem "Data PPQ-1003-R4.png" (captura de 2015-01-10). Ela é a **tabela de especificações genérica da Mean Well PPQ-1003A / PPQ-1003B**, não uma tabela da variante D ou R4. Valores que importam aqui:
  - CH2 (5 V) **faixa de corrente 2–15 A**, então o trilho de 5 V precisa de pelo menos 2 A de carga. CH1 3,3 V faixa 0–15 A.
  - Faixa de ajuste: CH1 3,14–3,63 V, CH2 4,75–5,5 V. Tolerância ±3 % em CH1 e CH2.
  - **Tempo de setup/subida 800 ms, 50 ms em carga total.** Tempo de sustentação (hold-up) 18 ms.
  - **OVP: CH1 3,6–4,3 V, CH2 5,75–6,75 V. "Shut down o/p voltage, re-power on to recover"** (com trava).
  - Sobrecarga: 105–135 % da potência nominal, limitação por corrente constante, recuperação automática.
  - Corrente de partida a frio (inrush) 40 A. Temperatura de trabalho −10 a +60 °C, com redução de carga (derating).
  Fonte: http://web.archive.org/web/20150110121012/https://dl.dropboxusercontent.com/u/25013786/Blog/Fuente%20PPQ-1003-R4/Data%20PPQ-1003-R4.png
- **NÃO VERIFICADO (dedução):** A oficina publicou a tabela A/B, o que sugere que ela também não tinha a folha da D ou da R4. A unidade da 815mfp é uma variante sob encomenda com saídas de 3,3 / 5,3 / 12 / 24 V, então os limiares de OVP acima podem não valer exatamente. Mesmo assim, nossa lista de peças inclui um **tiristor BT169D**, e isso combina com a OVP com trava ("re-power on to recover") descrita para a série A/B. Daí saem dois testes:
  1. Durante uma partida que falha, verificar se o portão do BT169D dispara, por exemplo observando a tensão portão–catodo ou a corrente do LED do opto.
  2. Verificar se reconectar só o J18, sem desligar a rede, realmente faz a fonte partir. Uma trava de OVP no secundário, mantida pela fonte auxiliar, normalmente não soltaria com a reconexão da carga. Se só reconectar já faz partir, a causa mais provável é carga mínima ou sequência de partida, dado o mínimo de 2 A no 5 V, e não a trava da OVP.
  Os 5,5 V medidos no trilho de 5,3 V estão abaixo da janela de OVP do CH2 da A/B, de 5,75–6,75 V. Os 2,9 V medidos no 3,3 V estão abaixo do piso de ajuste do CH1 da A/B, de 3,14 V.
- **FATO:** Nenhum outro post do blog trata de HP Designjet, Contex, Mean Well ou scanners. A busca no site retorna instrumentos de laboratório e fontes industriais: Siemens, Omron, Allen-Bradley, Agilent, Tektronix e outros. Fonte: https://electronicapascual.com/blog/?cat=3&paged=14
- **FATO:** A página "Nuestros clientes" lista clientes industriais e de defesa, sem trabalho com plotters ou scanners. Fonte: https://electronicapascual.com/blog/?page_id=911

### Relatos em fóruns

- **RELATO (Yoreparo, uns 5 anos atrás, sem respostas):** Um scanner HP Designjet 815MFP "no inicializa" (não inicializa). Ao ligar, acende o LED 2 da **driver board**. **A driver board foi trocada e o scanner continuou sem partir.** Eles a trocaram porque **desconectar as tensões da power board para a driver board faz acender o LED verde da fonte**. A placa eletrônica principal fica com **L1, L2 e L3 todos acesos**. Nenhum LED de erro na interface do usuário. A instalação do Windows 2000 do PC do painel também estava corrompida. Fonte: https://www.yoreparo.com/es/impresoras/preguntas/6495767/hp-desingjet-815mfp-no-inicializa-no-da-leds-o-mensaje-de-error
  - **NÃO VERIFICADO (dedução):** Isto combina com o nosso Defeito 1. A fonte só sobe quando parte da carga, o ramo da driver board, é retirada. Isso aponta para uma fonte que não consegue partir com a carga total ou com a sequência de partida, e trocar a driver board não ajudou, o que afasta o lado da carga. Diferente do nosso caso, este relato não diz nada sobre uma fonte ATX de PC fazer a unidade partir.

### Cópia em espanhol do manual de serviço (tradução automática)

- **FATO:** O Scribd hospeda uma tradução automática do Google para espanhol, com 194 páginas, de um manual de serviço de scanner HP, segunda edição de fevereiro de 2004, HP Sant Cugat del Vallès. O texto da capa cita o **hp designjet 815mfp (Q1279A)** e o **Scanner hp designjet 4200 (Q1280A)**. O cabeçalho das páginas diz "Manual de servicio del escáner HP Designjet 4500". Lista peças de reposição Q1278-60xxx, como o HD Q1278-60032 e o PC do painel Q1278-60034. Não baixei. Fonte: https://es.scribd.com/document/676882504/designjet-4500
  - **FATO (mesmo documento; a tradução embaralha a ordem do fluxograma):** O item "El sistema no enciende" (o sistema não liga) pergunta se o sistema está morto, ou seja, nenhum LED no scanner, tela do PC do painel preta e nenhum ruído de ventoinha. Manda verificar a tomada e os cabos de força entre a tomada e as unidades. Os candidatos à troca incluem **"Unidad de fuente de alimentación"** (unidade da fonte) e **"Tablero del conductor"** (driver board), além de "Borrar bloque de parámetros" (apagar bloco de parâmetros) e uma atualização de firmware.
  - **FATO (mesmo documento):** A tabela de erros de sistema lista **100-40084 "Fuente de alimentación de modo conmutado"** (fonte chaveada) como erro indicado por LED. O texto da ação corretiva ao lado está embaralhado; cita verificar cabos e trocar a placa eletrônica principal.
  - **FATO (mesmo documento):** Se a lâmpada não funciona, "verifique que la placa del controlador esté conectada a la unidad de fuente de alimentación" (verifique se a placa controladora está conectada à fonte).

## Defeito 2: FireWire Código 10

- **FATO:** Não achei **nenhum tópico em espanhol** sobre scanners Contex, HP 815mfp/4200 ou Vidar mostrando Código 10 ou ponto de exclamação amarelo no IEEE 1394. Todos os resultados em espanhol para "Código 10" eram páginas genéricas de Windows: Microsoft Q&A, tutoriais no YouTube e blogs de software de recuperação. Exemplo: https://learn.microsoft.com/es-es/answers/questions/2720917/este-dispositivo-no-puede-iniciar-c-digo-10
- **FATO (manual de serviço traduzido por máquina, mesmo documento do Scribd):**
  - A tabela de códigos de piscadas dos LEDs inclui **"Error en la placa de interfaz"** (erro na placa de interface) como uma das combinações.
  - O FAQ pergunta "¿Están correctamente conectados los cables de interfaz (USB o FireWire) al escáner y al PPC?" (os cabos de interface, USB ou FireWire, estão conectados corretamente ao scanner e ao PPC?).
  - Para **"No se encontró ningún escáner"** (nenhum scanner foi encontrado) as ações são "Reemplace el cable de interfaz" (troque o cabo de interface) e "Reemplace la placa de interfaz" (troque a placa de interface).
  - O fluxo de códigos de erro tem um ramo para **60-xxx**, perto de "Reemplace la placa de interfaz". A ordem está embaralhada, mas isso concorda com o mapeamento Contex conhecido 60-85 = chip 1394.
  - **SCANtest 6 Test 31** é uma "prueba de comunicación de la placa del controlador" (teste de comunicação da placa controladora).
  Fonte: https://es.scribd.com/document/676882504/designjet-4500
- **NÃO VERIFICADO (dedução):** Nada em espanhol contradiz o que já sabemos: instalar o WIDEsystem antes de conectar, usar a pilha 1394 legada e tratar o conector e a placa FireWire como frágeis.

## Outros (câmera/perfil, equivalentes, fornecedores de peças)

### Erros de câmera / de costura (stitching)
- **RELATO (Yoreparo, uns 17 anos atrás, sem respostas):** Um scanner HP Designjet 815 MFP (peça Q1298A / Q1279A, "parte del Plotter HP 800") mostrou **"error 32-244 Stitching of Camera A/B failed"**. Fonte: https://www.yoreparo.com/es/impresoras/preguntas/400023/falla-en-escaner-de-planos
- **FATO (manual traduzido por máquina):** No fluxo de códigos de erro, 30-xxx significa "Reemplazar lámpara" (trocar a lâmpada), e 40-xxx significa "Verifique el ajuste de la cámara. Si es necesario, reemplace la placa de la cámara" (verifique o ajuste da câmera; se necessário, troque a placa da câmera), com uma subpergunta "¿Es el código de error 40-136, 138 o 174-187?". Os códigos 100-4003x/4004x são erros da placa da câmera que mandam rodar o SCANtest 6 Test 9 e verificar os perfis de luz. Fonte: https://es.scribd.com/document/676882504/designjet-4500

### Fornecedores de peças (marketplaces em espanhol)
- **FATO:** Anúncio no eBay.es "Mean Well PPQ-1003-R4 100W AC-DC Switching Power Supply PCB for DesignJet 820mfp". Usada, compra imediata por 63 CAD (cerca de 40,89 EUR), preço de lista 90 CAD, envio de Saint-Georges, Canadá. Nas especificações do item, o MPN é **"PPQ-1003-R4 (also designated Q1277-60090)"** e o modelo compatível é **HP Designjet 820mfp**. Observações do vendedor: leve oxidação em algumas soldas, sem trincas nem queimaduras. Fonte: https://www.ebay.es/itm/117440058035
  - **NÃO VERIFICADO:** Não consegui confirmar a equivalência com Q1277-60090 em nenhum outro lugar; uma busca na web por esse número deu zero resultados. Se estiver certa, a mesma placa R4 também vai na 820mfp, um segundo número HP para procurar doadoras. Um trecho do Mercado Libre MX mostra "Hp Designjet 4500 Scanner Q1277a", então Q1277 parece ser o prefixo do scanner 4500. É só um trecho de busca: https://listado.mercadolibre.com.mx/hp-designjet-4500-scanner-q1277a
- **FATO:** Anúncio no eBay.es "HP Designjet 815mfp, 4200 Scanner, CC800 Copier Power Supply Q1278-60072". Vendedor lpscomputer ("Designjet Store"), "Refurbished and tested", 89,06 USD (cerca de 82 EUR), 2 disponíveis, envio da Califórnia. Fonte: https://www.ebay.es/itm/377694347677
- **FATO (lista de resultados de busca no eBay.es; não abri os anúncios):** O mesmo vendedor anuncia "Q1261-60011 Designjet 815mfp Scanner Driver Board" por 188,33 EUR (https://www.ebay.es/itm/377694347732) e "Q1261-60013 Designjet 815mfp Camera Board" por 55,28 EUR (https://www.ebay.es/itm/377694347692).
- **NÃO VERIFICADO (só o título):** "MEAN WELL PPQ-1003N-R1-ES", 45 EUR, envio da Polônia. Não se sabe se a variante N serve; só vi o título nos resultados do eBay.es. https://www.ebay.es/itm/307273304394
- **FATO:** Uma loja espanhola vende "Disco Duro Plotter HP 815 MFP IDE" (ref. HD-815MFP-IDE / Q1279A) por 156 EUR mais IVA, com uma versão SATA pelo mesmo preço. Só importa se o HD do PC do painel precisar ser trocado. Fonte: https://www.impresoras-hp.es/hp-815/345-disco-duro-plotter-hp-815mfp-ide.html
- **NÃO VERIFICADO (trecho; o Mercado Libre mostrou tela de login):** "Placa Controladora Del Escáner Designjet 815mfp Q1261-60011", Mercado Libre MX: https://www.mercadolibre.com.mx/placa-controladora-del-escaner-designjet-815mfp-q126160011/up/MLMU3781543496

### Contatos de assistência na Espanha
- **FATO:** A Cadtec Gran Formato se descreve como "Importador y Servicio Técnico Oficial de CONTEX y Es-Te en España" (importador e serviço técnico oficial da CONTEX e da Es-Te na Espanha). O site não cita modelos FireWire antigos. Fonte: https://www.cadtecgranformato.com/
- **FATO:** A plotter-hp.com (Madri, Bilbao, Barcelona) oferece conserto de HP Designjet no local e tem uma página da 815mfp. Cobre o lado da impressora; não há nada sobre a fonte do scanner nem sobre FireWire. Fonte: https://plotter-hp.com/plotter-hp/designjet-815mfp.html

### Equivalentes
- **FATO:** Nada novo em espanhol. Os nomes Vidar Atlas e Select só aparecem em páginas em inglês ou da Contex, por exemplo https://contex.com/support/xl-tx-series/.

## Buscas feitas

Todas as buscas usaram a busca Firecrawl, salvo indicação. O idioma é espanhol, salvo indicação.

| # | Consulta | Idioma / ferramenta | Resultado |
|---|---|---|---|
| 1 | `PPQ-1003-R4 815mfp` | ES/EN | Achou a Electrónica Pascual |
| 2 | `PPQ-1003 fuente reparación plotter HP` | ES | Conserto genérico de plotter |
| 3 | `site:electronicapascual.com HP OR plotter OR fuente OR escaner` | ES | Só o post da PPQ é relevante |
| 4 | `electronicapascual.com "Mean Well" OR "meanwell" OR "scaner" OR "Contex" OR "Designjet"` | ES | Nada além disso |
| 5 | Wayback `archive.org/wayback/available` para as 4 imagens do Dropbox | ferramenta | 2 de 4 arquivadas (tabela de especificações, foto da placa) |
| 6 | `"PPQ-1003" fuente` | ES | 0 |
| 7 | `"815mfp" escáner fuente no enciende` | ES | Manual no Scribd, páginas HP |
| 8 | `"Q1278-60072"` | – | 0 resultados na web (achado depois no eBay.es) |
| 9 | `plotter HP 815mfp escáner no enciende fuente` | ES, WebSearch | Genérico |
| 10 | `site:forosdeelectronica.com plotter escaner HP fuente Mean Well no arranca` | ES | 0 |
| 11 | `site:yoreparo.com escaner Contex OR "815mfp" OR "designjet 815" OR "scanner 4200"` | ES | 2 tópicos |
| 12 | `site:todoexpertos.com plotter HP 815 escaner OR "Contex" escáner` | ES | 0 |
| 13 | `forosdeelectronica fuente conmutada no arranca "a veces" arranca al desconectar carga reconectar conector` | ES | Tópicos genéricos de fonte chaveada |
| 14 | `"código 10" FireWire escáner "no se puede iniciar" 1394 Windows` | ES | Código 10 genérico |
| 15 | `escáner Contex FireWire "código 10" OR "signo de exclamación" OR "no lo reconoce" WIDEsystem` | ES | Nada específico |
| 16 | `"designjet 815" escaner firewire tarjeta` | ES/EN | Páginas de peças em inglês |
| 17 | `mercadolibre escaner HP 815mfp OR "scanner 4200" OR "Contex" plano gran formato` | ES | Tela de login do ML |
| 18 | `site:mercadolibre.com.mx OR .com.ar OR .cl OR .com.co "4200" OR "815" escaner HP designjet` | ES | Só trechos |
| 19 | `mercadolibre fuente "Mean Well" "PPQ-1003" OR "PPQ1003" OR "PPQ-100"` | ES | Só datasheets |
| 20 | `"Vidar Atlas" escáner` | ES | Só páginas em inglês e da Contex |
| 21 | YouTube: `HP 815mfp escaner`, `escaner Contex reparacion`, `PPQ-1003 Mean Well`, `escaner HP designjet 4200 falla` | ES, provedor YouTube | Nenhum vídeo de conserto em espanhol |
| 22 | `FAN4803 fuente no arranca` | ES | Vídeos genéricos de fonte de PC |
| 23 | `"cc800ps" OR "Chameleon 36" OR "Cougar 36" escáner Contex español` | ES | Só página da Contex |
| 24 | `taringa escaner planos HP designjet 815 OR Contex firewire` | ES | Nada do Taringa |
| 25 | `"escáner" "Contex" firewire "no reconoce" OR "no detecta" OR "código 10"` | ES, WebSearch | Nada específico em espanhol |
| 26 | `"Mean Well" fuente cuádruple reparación "no arranca" 3,3V mag amp` | ES, WebSearch | Só lojas |
| 27 | `justanswer escaner plotter HP 815 mfp no enciende` | ES, WebSearch | Não relevante |
| 28 | `"WIDEsystem" Contex escáner instalación controlador` | ES | Páginas da Contex em inglês |
| 29 | `escaner gran formato firewire IEEE 1394 tarjeta Windows 7 ...` | ES | Revendedores Contex espanhóis |
| 30 | `mercadolibre escaner Contex Chameleon OR Cougar OR "Crystal" OR "Magnum" usado` | ES | Nada |
| 31 | `site:escanerdeplanos.com OR site:cadtecgranformato.com firewire OR reparación ...` | ES | Cadtec: serviço oficial Contex |
| 32 | Provedor eBay.es: `815mfp`, `PPQ-1003`, `Contex escaner firewire` | ES | Anúncio R4 / Q1277-60090, anúncio Q1278-60072 |
| 33 | `"Q1277-60090"` | – | 0 |
| 34 | `foro plotter escáner planos "no enciende" "fuente" HP 4200 OR 815 OR 4500 OR Contex` | ES | Só lado da impressora |
| 35 | `"escaner" "4500" OR "4200" HP designjet "error 30" OR "error 40" OR "perfil de luz" ...` | ES | Nada |

## Não encontrado

- **Electrónica Pascual:** sem preços, sem lista de peças trocadas, sem causa raiz, sem comentários, sem outros modelos afetados. O post é só fotos e uma lista de defeitos. Duas das quatro imagens não foram arquivadas: o GIF da HP 815mfp e a foto das quatro fontes na bancada.
- **Forosdeelectronica, Todoexpertos, Taringa:** nenhum tópico sobre PPQ-1003, os scanners 815mfp/4200/cc800ps, Contex ou Vidar.
- **Mercado Libre (MX/AR/CL/CO):** as páginas ficam atrás de uma tela de login e verificação de conta. Só tenho trechos de busca, e nenhum anúncio de PPQ-1003 ou Q1278-60072 apareceu lá.
- **YouTube em espanhol:** nenhum vídeo de conserto do scanner da 815mfp, de scanner Contex ou da PPQ-1003.
- **Código 10 / IEEE 1394 em espanhol:** nada específico de scanners Contex, HP ou Vidar.
- **Oficinas de conserto Mean Well em espanhol** além da Electrónica Pascual: nenhuma cita a PPQ-1003.
- **Q1277-60090:** nenhuma confirmação independente de que equivale à PPQ-1003-R4.
