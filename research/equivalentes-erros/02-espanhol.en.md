Versão em português (principal): [02-espanhol.md](02-espanhol.md)

## Resumo (pt-BR)

- **Oficina espanhola identificada:** é a **Electrónica Pascual (Madri)**. Ela publicou um único post sobre o assunto: "Reparar Fuente PPQ-1003-R4", de 4/6/2013. O post traz quatro PPQ-1003-R4 de HP 815mfp na bancada ao mesmo tempo. Não tem preço, não diz que peças foram trocadas, não tem comentários e não cita outros modelos HP/Contex. O site não publica tabela de preços. A frase "partida aleatória/temperatura" já era conhecida. O que é novo vem abaixo.
- **A "ficha técnica" que a oficina publicou (recuperada do Wayback) é a tabela genérica da Mean Well PPQ-1003A/B, não a da variante D/R4.** Pontos úteis dela: no CH2 (5 V) a **carga mínima é 2 A**; o tempo de subida é **800 ms**; a **OVP** dispara em CH1 3,6–4,3 V e CH2 5,75–6,75 V, **desliga a saída e só volta ao religar a rede**; a sobrecarga tem limitação de corrente e se recupera sozinha. Dedução: o BT169D da nossa placa combina com essa trava de OVP. Vale medir se o gate do BT169D dispara numa partida que falha.
- **Peça doadora mais barata / segundo número HP:** um anúncio no eBay.es vende uma **PPQ-1003-R4 "also designated Q1277-60090"**, tirada de uma **HP DesignJet 820mfp** (usada, 63 CAD ≈ 41 EUR, vendedor no Canadá). Se o número estiver certo, o grupo de doadores vai além do 815mfp/4200/cc800ps e inclui a 820mfp e, possivelmente, a família Q1277 (scanner 4500). É alegação do vendedor; não confirmei.
- **No mesmo eBay.es:** a LPS vende a fonte **Q1278-60072 recondicionada e testada por 89,06 USD** (2 em estoque), além de driver board Q1261-60011 e camera board Q1261-60013.
- **Relato muito parecido com o Erro 1 (Yoreparo):** um 815mfp que "não inicializa". O LED 2 da driver board acende. **Trocaram a driver board e nada mudou.** O LED verde da fonte **só acende quando se desconectam as tensões que vão da power board para a driver board**. A main board fica com L1, L2 e L3 acesos. Ninguém respondeu. Isso reforça que a fonte cai sob carga ou na sequência de partida.
- **Manual de serviço HP traduzido por máquina para espanhol (Scribd):** tem fluxograma "El sistema no enciende" com fonte e driver board como suspeitos, erro de sistema **100-40084 = "fuente de alimentación de modo conmutado"**, tabela de LEDs com **"Error en la placa de interfaz"**, e o caso "No se encontró ningún escáner" leva a trocar o cabo e depois a placa de interface. Também lista o código 60-xxx. O texto está embaralhado; serve como pista, não como procedimento.
- **Contato oficial Contex na Espanha:** a Cadtec Gran Formato se apresenta como importador e serviço técnico oficial da Contex. O site não diz se atende modelos FireWire antigos.
- **Erro 2 (Código 10):** **não achei nada em espanhol** específico de Contex/HP com FireWire. Só páginas genéricas de "Código 10".
- **Sem resultado:** Forosdeelectronica, Todoexpertos, Taringa, YouTube em espanhol e "Vidar Atlas" em espanhol. O Mercado Libre bloqueou o acesso com tela de login, então só tenho trechos de busca.

---

# Spanish-language sources (Spain and Latin America): HP Designjet 815mfp / Contex scanner

Scope: Spanish-language web (Spain and Latin America): forums, workshops, marketplaces, YouTube. Research date: 2026-12-05.
Labels: **FACT** = I read it on the page or document. **REPORT** = forum anecdote I read. **UNVERIFIED** = search snippet only, or my own deduction (marked "deduction").

## Fault 1: PSU start

### The Spanish workshop: Electrónica Pascual (Madrid)

- **FACT:** The workshop is Electrónica Pascual (Electrónica J.F. Pascual), Paseo Imperial, Madrid. It repairs lab, industrial and telecom equipment, and its brand list includes HP/Agilent. Its maintenance page publishes no prices. It only says its prices are "inferiores a los que les ofrecen los servicios de mantenimiento oficiales". Contact listed there: tel. 91 564 11 01 / 630 675 310, info@electronicapascual.com. Source: https://www.electronicapascual.com/ma/mantenimiento.htm
- **FACT:** The only post about this PSU is "Reparar Fuente PPQ-1003-R4", dated 4 June 2013 and filed under Breves and Mantenimiento. Its full text: it shows images from the repair of quad-output switching supplies **PPQ-1003-R4** "que se usan en equipos HP 815mfp", described as large-format scanners. It lists the most frequent faults as "No encienden, no dan correctamente las tensiones de salida, encendido aleatorio o dependiente de la temperatura". The photos are captioned "Cuatro fuentes en el banco de trabajo" and "Vista superior e inferior de la fuente PPQ-1003-R4". **The post names no parts, no repair method and no price.** Source: https://electronicapascual.com/blog/?p=2133
- **FACT:** The post has no comments. Its comment RSS feed has no items. Source: http://electronicapascual.com/blog/?feed=rss2&p=2133
- **FACT:** The images were hosted on an old public Dropbox folder that is now dead. The Wayback Machine kept the "Data PPQ-1003-R4.png" image (snapshot 2015-01-10). It is the **generic Mean Well PPQ-1003A / PPQ-1003B spec table**, not a table for the D or R4 variant. Values that matter here:
  - CH2 (5 V) **current range 2–15 A**, so the 5 V rail needs at least 2 A of load. CH1 3.3 V range 0–15 A.
  - Adjustment range: CH1 3.14–3.63 V, CH2 4.75–5.5 V. Tolerance ±3 % on CH1 and CH2.
  - **Setup/rise time 800 ms, 50 ms at full load.** Hold-up time 18 ms.
  - **OVP: CH1 3.6–4.3 V, CH2 5.75–6.75 V. "Shut down o/p voltage, re-power on to recover"** (latching).
  - Overload: 105–135 % of rated power, constant-current limiting, recovers automatically.
  - Cold-start inrush 40 A. Working temperature −10 to +60 °C, with derating.
  Source: http://web.archive.org/web/20150110121012/https://dl.dropboxusercontent.com/u/25013786/Blog/Fuente%20PPQ-1003-R4/Data%20PPQ-1003-R4.png
- **UNVERIFIED (deduction):** The workshop posted the A/B table, which suggests it had no D or R4 sheet either. The 815mfp unit is a custom variant with 3.3 / 5.3 / 12 / 24 V outputs, so the OVP thresholds above may not apply exactly. Still, our parts list includes a **BT169D thyristor**, and that fits the latching OVP ("re-power on to recover") described for the A/B series. Two tests follow from this:
  1. During a failed start, check whether the BT169D gate fires, for example by watching gate–cathode voltage or the opto LED current.
  2. Check whether replugging J18 alone, without cycling AC, really restarts the supply. A secondary-side OVP latch that is held by the aux supply would normally not release on a load replug. If replugging alone does restart it, the cause is more likely minimum load or start sequencing, given the 2 A minimum on 5 V, than the OVP latch.
  The measured 5.5 V on the 5.3 V rail is below the A/B CH2 OVP window of 5.75–6.75 V. The measured 2.9 V on 3.3 V is below the A/B CH1 adjustment floor of 3.14 V.
- **FACT:** No other post on the blog covers HP Designjet, Contex, Mean Well or scanners. Searching the site returns lab instruments and industrial PSUs: Siemens, Omron, Allen-Bradley, Agilent, Tektronix and others. Source: https://electronicapascual.com/blog/?cat=3&paged=14
- **FACT:** The "Nuestros clientes" page lists industrial and defence clients, with no plotter or scanner work. Source: https://electronicapascual.com/blog/?page_id=911

### Forum reports

- **REPORT (Yoreparo, roughly 5 years old, no replies):** An HP Designjet 815MFP scanner "no inicializa". At power-on, LED 2 on the **driver board** lights. **The driver board was replaced and the scanner still did not start.** They had replaced it because **disconnecting the voltages from the power board to the driver board makes the PSU's green LED light**. The main electronics board stays with **L1, L2 and L3 all on**. No error LEDs on the user interface. The panel PC's Windows 2000 install was also corrupted. Source: https://www.yoreparo.com/es/impresoras/preguntas/6495767/hp-desingjet-815mfp-no-inicializa-no-da-leds-o-mensaje-de-error
  - **UNVERIFIED (deduction):** This matches our Fault 1. The PSU comes up only when part of its load, the driver board branch, is removed. That points to a PSU that cannot start into the full load or the start-up sequence, and replacing the driver board did not help, which points away from the load side. Unlike our case, this report says nothing about a PC ATX supply starting the unit.

### Spanish service-manual copy (machine-translated)

- **FACT:** Scribd hosts a 194-page Google machine translation into Spanish of an HP scanner service manual, second edition February 2004, HP Sant Cugat del Vallès. The cover text names the **hp designjet 815mfp (Q1279A)** and **Scanner hp designjet 4200 (Q1280A)**. The running header reads "Manual de servicio del escáner HP Designjet 4500". It lists Q1278-60xxx spares such as the HDD Q1278-60032 and panel PC Q1278-60034. I did not download it. Source: https://es.scribd.com/document/676882504/designjet-4500
  - **FACT (same document; the translation scrambles the flowchart order):** The "El sistema no enciende" entry asks whether the system is dead, meaning no LED on the scanner, a black panel-PC screen and no fan noise. It says to check the wall outlet and the power cables between outlet and units. Its replacement candidates include **"Unidad de fuente de alimentación"** and **"Tablero del conductor"** (driver board), plus "Borrar bloque de parámetros" and a firmware update.
  - **FACT (same document):** The system error table lists **100-40084 "Fuente de alimentación de modo conmutado"** as an LED-coded error. The corrective-action text next to it is garbled; it mentions checking cables and replacing the main electronics board.
  - **FACT (same document):** If the lamp does not work, "verifique que la placa del controlador esté conectada a la unidad de fuente de alimentación".

## Fault 2: FireWire Code 10

- **FACT:** I found **no Spanish-language thread** about Contex, HP 815mfp/4200 or Vidar scanners showing Code 10 or a yellow exclamation mark on IEEE 1394. All Spanish "Código 10" results were generic Windows pages: Microsoft Q&A, YouTube how-tos and recovery-software blogs. Example: https://learn.microsoft.com/es-es/answers/questions/2720917/este-dispositivo-no-puede-iniciar-c-digo-10
- **FACT (machine-translated service manual, same Scribd document):**
  - The LED blink-code table includes **"Error en la placa de interfaz"** as one combination.
  - The FAQ asks "¿Están correctamente conectados los cables de interfaz (USB o FireWire) al escáner y al PPC?".
  - For **"No se encontró ningún escáner"** the actions are "Reemplace el cable de interfaz" and "Reemplace la placa de interfaz".
  - The error-code flow has a branch for **60-xxx**, near "Reemplace la placa de interfaz". The order is scrambled, but this agrees with the known Contex mapping 60-85 = 1394 chip.
  - **SCANtest 6 Test 31** is a "prueba de comunicación de la placa del controlador".
  Source: https://es.scribd.com/document/676882504/designjet-4500
- **UNVERIFIED (deduction):** Nothing in Spanish contradicts what we already know: install WIDEsystem before connecting, use the legacy 1394 stack, and treat the FireWire connector and board as fragile.

## Other (camera/profile, equivalents, parts sources)

### Camera / stitching errors
- **REPORT (Yoreparo, about 17 years old, no replies):** An HP Designjet 815 MFP scanner (part Q1298A / Q1279A, "parte del Plotter HP 800") showed **"error 32-244 Stitching of Camera A/B failed"**. Source: https://www.yoreparo.com/es/impresoras/preguntas/400023/falla-en-escaner-de-planos
- **FACT (machine-translated manual):** In the error-code flow, 30-xxx means "Reemplazar lámpara", and 40-xxx means "Verifique el ajuste de la cámara. Si es necesario, reemplace la placa de la cámara", with a sub-question "¿Es el código de error 40-136, 138 o 174-187?". Codes 100-4003x/4004x are camera-board errors that tell you to run SCANtest 6 Test 9 and check the light profiles. Source: https://es.scribd.com/document/676882504/designjet-4500

### Parts sources (Spanish marketplaces)
- **FACT:** eBay.es listing "Mean Well PPQ-1003-R4 100W AC-DC Switching Power Supply PCB for DesignJet 820mfp". Used, buy-it-now 63 CAD (about 40.89 EUR), list price 90 CAD, ships from Saint-Georges, Canada. In the item specifics the MPN is **"PPQ-1003-R4 (also designated Q1277-60090)"** and the compatible model is **HP Designjet 820mfp**. Seller notes: light oxidation on some solder joints, no cracks or burns. Source: https://www.ebay.es/itm/117440058035
  - **UNVERIFIED:** I could not confirm the Q1277-60090 cross-reference anywhere else; a web search for it returned zero results. If it is right, the same R4 board is also fitted in the 820mfp, a second HP part number to search for donors. A Mercado Libre MX snippet shows "Hp Designjet 4500 Scanner Q1277a", so Q1277 looks like the 4500-scanner prefix. That is a snippet only: https://listado.mercadolibre.com.mx/hp-designjet-4500-scanner-q1277a
- **FACT:** eBay.es listing "HP Designjet 815mfp, 4200 Scanner, CC800 Copier Power Supply Q1278-60072". Seller lpscomputer ("Designjet Store"), "Refurbished and tested", 89.06 USD (about 82 EUR), 2 available, ships from California. Source: https://www.ebay.es/itm/377694347677
- **FACT (search result list on eBay.es; I did not open the listings):** The same seller lists "Q1261-60011 Designjet 815mfp Scanner Driver Board" at 188.33 EUR (https://www.ebay.es/itm/377694347732) and "Q1261-60013 Designjet 815mfp Camera Board" at 55.28 EUR (https://www.ebay.es/itm/377694347692).
- **UNVERIFIED (title only):** "MEAN WELL PPQ-1003N-R1-ES", 45 EUR, ships from Poland. The N variant is not known to fit; I only saw the title in the eBay.es results. https://www.ebay.es/itm/307273304394
- **FACT:** A Spanish shop sells "Disco Duro Plotter HP 815 MFP IDE" (ref. HD-815MFP-IDE / Q1279A) for 156 EUR plus VAT, with a SATA version at the same price. This matters only if the panel PC's HDD needs replacing. Source: https://www.impresoras-hp.es/hp-815/345-disco-duro-plotter-hp-815mfp-ide.html
- **UNVERIFIED (snippet; Mercado Libre showed a login wall):** "Placa Controladora Del Escáner Designjet 815mfp Q1261-60011", Mercado Libre MX: https://www.mercadolibre.com.mx/placa-controladora-del-escaner-designjet-815mfp-q126160011/up/MLMU3781543496

### Service contacts in Spain
- **FACT:** Cadtec Gran Formato describes itself as "Importador y Servicio Técnico Oficial de CONTEX y Es-Te en España". Its site does not mention legacy FireWire models. Source: https://www.cadtecgranformato.com/
- **FACT:** plotter-hp.com (Madrid, Bilbao, Barcelona) offers on-site HP Designjet repair and has an 815mfp page. It covers the printer side; there is nothing about the scanner PSU or FireWire. Source: https://plotter-hp.com/plotter-hp/designjet-815mfp.html

### Equivalents
- **FACT:** Nothing new in Spanish. Vidar Atlas and Select names appear only on English or Contex pages, for example https://contex.com/support/xl-tx-series/.

## Searches run

All searches used Firecrawl search unless noted. Language is Spanish unless noted.

| # | Query | Language / tool | Result |
|---|---|---|---|
| 1 | `PPQ-1003-R4 815mfp` | ES/EN | Found Electrónica Pascual |
| 2 | `PPQ-1003 fuente reparación plotter HP` | ES | Generic plotter repair |
| 3 | `site:electronicapascual.com HP OR plotter OR fuente OR escaner` | ES | Only the PPQ post is relevant |
| 4 | `electronicapascual.com "Mean Well" OR "meanwell" OR "scaner" OR "Contex" OR "Designjet"` | ES | Nothing more |
| 5 | Wayback `archive.org/wayback/available` for the 4 Dropbox images | tool | 2 of 4 archived (spec table, board photo) |
| 6 | `"PPQ-1003" fuente` | ES | 0 |
| 7 | `"815mfp" escáner fuente no enciende` | ES | Scribd manual, HP pages |
| 8 | `"Q1278-60072"` | – | 0 web results (found later on eBay.es) |
| 9 | `plotter HP 815mfp escáner no enciende fuente` | ES, WebSearch | Generic |
| 10 | `site:forosdeelectronica.com plotter escaner HP fuente Mean Well no arranca` | ES | 0 |
| 11 | `site:yoreparo.com escaner Contex OR "815mfp" OR "designjet 815" OR "scanner 4200"` | ES | 2 threads |
| 12 | `site:todoexpertos.com plotter HP 815 escaner OR "Contex" escáner` | ES | 0 |
| 13 | `forosdeelectronica fuente conmutada no arranca "a veces" arranca al desconectar carga reconectar conector` | ES | Generic SMPS threads |
| 14 | `"código 10" FireWire escáner "no se puede iniciar" 1394 Windows` | ES | Generic Code 10 |
| 15 | `escáner Contex FireWire "código 10" OR "signo de exclamación" OR "no lo reconoce" WIDEsystem` | ES | Nothing specific |
| 16 | `"designjet 815" escaner firewire tarjeta` | ES/EN | English parts pages |
| 17 | `mercadolibre escaner HP 815mfp OR "scanner 4200" OR "Contex" plano gran formato` | ES | ML login wall |
| 18 | `site:mercadolibre.com.mx OR .com.ar OR .cl OR .com.co "4200" OR "815" escaner HP designjet` | ES | Snippets only |
| 19 | `mercadolibre fuente "Mean Well" "PPQ-1003" OR "PPQ1003" OR "PPQ-100"` | ES | Datasheets only |
| 20 | `"Vidar Atlas" escáner` | ES | English and Contex pages only |
| 21 | YouTube: `HP 815mfp escaner`, `escaner Contex reparacion`, `PPQ-1003 Mean Well`, `escaner HP designjet 4200 falla` | ES, YouTube provider | No Spanish repair videos |
| 22 | `FAN4803 fuente no arranca` | ES | Generic PC PSU videos |
| 23 | `"cc800ps" OR "Chameleon 36" OR "Cougar 36" escáner Contex español` | ES | Contex page only |
| 24 | `taringa escaner planos HP designjet 815 OR Contex firewire` | ES | Nothing from Taringa |
| 25 | `"escáner" "Contex" firewire "no reconoce" OR "no detecta" OR "código 10"` | ES, WebSearch | Nothing specific in Spanish |
| 26 | `"Mean Well" fuente cuádruple reparación "no arranca" 3,3V mag amp` | ES, WebSearch | Shops only |
| 27 | `justanswer escaner plotter HP 815 mfp no enciende` | ES, WebSearch | Not relevant |
| 28 | `"WIDEsystem" Contex escáner instalación controlador` | ES | English Contex pages |
| 29 | `escaner gran formato firewire IEEE 1394 tarjeta Windows 7 ...` | ES | Spanish Contex dealers |
| 30 | `mercadolibre escaner Contex Chameleon OR Cougar OR "Crystal" OR "Magnum" usado` | ES | Nothing |
| 31 | `site:escanerdeplanos.com OR site:cadtecgranformato.com firewire OR reparación ...` | ES | Cadtec: official Contex service |
| 32 | eBay.es provider: `815mfp`, `PPQ-1003`, `Contex escaner firewire` | ES | R4 / Q1277-60090 listing, Q1278-60072 listing |
| 33 | `"Q1277-60090"` | – | 0 |
| 34 | `foro plotter escáner planos "no enciende" "fuente" HP 4200 OR 815 OR 4500 OR Contex` | ES | Printer-side only |
| 35 | `"escaner" "4500" OR "4200" HP designjet "error 30" OR "error 40" OR "perfil de luz" ...` | ES | Nothing |

## Not found

- **Electrónica Pascual:** no prices, no list of replaced parts, no root cause, no comments, no other affected models. The post is photos plus one fault list. Two of the four images were not archived: the HP 815mfp GIF and the four-PSU bench photo.
- **Forosdeelectronica, Todoexpertos, Taringa:** no thread about PPQ-1003, the 815mfp/4200/cc800ps scanners, Contex or Vidar.
- **Mercado Libre (MX/AR/CL/CO):** pages sit behind a login and account-verification wall. I only have search snippets, and no PPQ-1003 or Q1278-60072 listing turned up there.
- **YouTube in Spanish:** no repair video of the 815mfp scanner, a Contex scanner or the PPQ-1003.
- **Code 10 / IEEE 1394 in Spanish:** nothing specific to Contex, HP or Vidar scanners.
- **Spanish-language Mean Well repair shops** other than Electrónica Pascual: none mention the PPQ-1003.
- **Q1277-60090:** no independent confirmation that it equals PPQ-1003-R4.
