Versão em português (principal): [01-portugues.md](01-portugues.md)

## Resumo (pt-BR)

- **Não achei nenhum relato em português** (Brasil ou Portugal) sobre nenhum dos dois defeitos (fonte que não parte; FireWire Código 10 / "scanner não encontrado") em nenhum dos nomes (815mfp, Scanner 4200, cc800ps, Contex Cougar/Chameleon, Vidar Atlas). Clube do Hardware, Adrenaline, Zwame, Reclame Aqui e as buscas no YouTube não trouxeram nada específico.
- **Achado novo e forte (documento HP, em inglês, mas publicado no site HP Brasil):** a mensagem "scanner not found" acontece **só com o software 3.0.1**, que é a versão instalada aqui. Ela aparece quando a lâmpada desliga pelo agendamento com o JetImage aberto. A HP manda fechar o JetImage antes de deixar a máquina sozinha ou voltar a um CD de recuperação anterior ao 3.0.1. FATO.
- **Achado novo (PDF HP de reprodução de cor, família cc800ps/815mfp/4200):** quando aparece "No scanner was found", não precisa reiniciar a tela de toque: basta desconectar e reconectar o cabo FireWire na tela de toque e apertar Rescan (Setup → Scan Options → Scanner → Rescan Bus). FATO.
- O manual da cc800ps **em português** (2003) manda verificar o "**cabo USB** entre o scanner e a tela de toque". O texto é FATO. O que ele quer dizer é dedução: erro de tradução ou interface diferente na cc800ps original. Não usar como guia para a 815mfp.
- **A Mean Well PPQ-1003D saiu de linha:** um distribuidor autorizado europeu diz "este produto não é mais vendido" (FATO). No Brasil, a distribuidora oficial Mean Well é a LRI (FATO), mas a busca por PPQ-1003 na loja deles não achou nada, e a busca pareceu falhar também para outro modelo, então o resultado é inconclusivo.
- **Contex no Brasil:** a AKAD foi a representante da Contex (artigo de 2011 arquivado, FATO). O site atual da AKAD não mostra mais Contex (dedução). A Scansystem vende a linha Contex atual (FATO). Em Portugal, a InterMédia (Coimbra) vende Contex atual (FATO). Nenhuma delas anuncia conserto de modelos antigos.
- **Peças no Brasil:** o Mercado Livre bloqueou a leitura automática. Pelos trechos de busca, só aparecem peças do lado da **impressora** 815/800 (painel, fonte da DesignJet 500/800, correias), nenhuma Q1278-60072, Q1278-60015 ou PPQ-1003D (NÃO VERIFICADO). Não achei nada no OLX nem no Reclame Aqui.
- **Assistências em SP:** a Intercompnet (Campo Belo) aparece na busca com "recuperação de fonte interna" em scanner HP, mas a página dá 404 hoje (NÃO VERIFICADO). Nenhuma assistência brasileira cita 815mfp, 4200 ou Contex pelo nome.
- A Loja do Plotter (BR) registra para a 815mfp: lançamento em maio/2003, descontinuação em maio/2006, fim do suporte HP em maio/2011 (FATO).

---

## Fault 1: PSU start

Nothing in Portuguese adds to the circuit-level knowledge in the brief.

- **NOT FOUND:** no Portuguese-language (BR/PT) forum, video or listing that discusses the PPQ-1003D / PPQ-1003-R4, the FAN4803 in this supply, or a 815mfp/4200/cc800ps scanner that won't power up. The searches are listed below.
- **FATO.** Mean Well PPQ-1003D is no longer sold. An authorized Mean Well distributor (JDC, Slovakia) says: "Tento produkt sa už nepredáva" ("this product is no longer sold"); specs 3.3 V 0–15 A, 5 V 2–15 A, 12 V 0.2–3 A, 24 V 0–1 A, 178×108×38 mm. https://www.meanwell.sk/napajacie-zdroje/open-frame/open-frame-standard/ppq-100/show/ppq-1003d-open-frame
- **NÃO VERIFICADO (search snippet only).** Mean Well Australia lists the PPQ-1003 series as "Discontinued". https://www.meanwellaustralia.com.au/products/PPQ-1003
- **NÃO VERIFICADO (search snippet only).** A US seller lists "Mean Well PPQ-1003-R4 / PPQ-1003A" as new stock. The snippet pairs the R4 board marking with the **A** variant (−5 V output), not the D variant (24 V). Check the output set before buying anything sold as "PPQ-1003-R4". https://www.thebestpartinc.com/ppq-1003-r4.html
- **FATO.** LRI's Brazilian Mean Well FAQ (a translation of the official Mean Well FAQ) says that in Brazil the original sales channel for RMA is usually LRI, the official distributor, or the Mean Well Brasil store. It does not mention PPQ. https://meanwell.lri.com.br/faq
- **FATO / inconclusive.** The meanwellbrasil.com.br site search for "PPQ-1003" returned "não encontramos o produto". A control search for "RQ-125" returned the same page, so the search URL may not work and this proves nothing. https://meanwellbrasil.com.br/search?q=PPQ-1003

## Fault 2: FireWire Code 10

No Portuguese report of Code 10 on this scanner. The most useful items are HP documents in English, one of them served from HP's Brazilian site. They are new relative to the brief.

- **FATO.** HP doc c00264132, "HP Designjet cc800ps, 815mfp and 4200 Scanner – Scanner not Found Message":
  - The message appears after long idle periods (especially overnight) and "only occurs on systems running version 3.0.1 Software".
  - Cause: the JetImage software is open when the scheduled lamp shut-off happens.
  - Workaround: exit JetImage before leaving the unit unattended. If that fails, the only options are a recovery CD older than 3.0.1 or rebooting the touchscreen.
  - The same text is on the br-pt site, flagged "não está disponível no idioma local".
  - Relevant because the owner runs HP software 3.0.1. The doc is about the HP touch-screen PC, not a third-party Windows 2000 PC with WIDEsystem, so how far it applies here is a deduction.
  - https://support.hp.com/br-pt/document/c00264132
- **FATO.** HP "Color Reproduction for the HP Large Format Color Copiers family: cc800ps, 815mfp, 5500mfp and 4200 scanner" (DesignJet Scan software 2.6.4 or later):
  - "When you power back on the scanner after the maintenance process, or when the message 'No scanner was found' appears, it is not necessary to restart the Touch Screen. Just disconnect the FireWire cable of your Touch Screen, connect it again and then press the Rescan button."
  - Detection can be checked under Setup → Scan Options → Scanner → Rescan Bus.
  - http://h10032.www1.hp.com/ctg/Manual/c00218057.pdf
- **FATO.** Portuguese HP cc800ps on-line manual (2003, "djcc-30.htm", mirrored by ManualsLib):
  - Section "O problema é que nenhum scanner foi encontrado".
  - Steps: 1. check the scanner is on; 2. "Verifique se está inserido corretamente o cabo USB entre o scanner e a tela de toque"; 3. press "Redigitalizar" (Rescan).
  - It says **USB**, while the English 815mfp error-message doc says FireWire. Whether that is a translation error or the original cc800ps used a different link is a **dedução**, not checked.
  - https://www.manualslib.de/manual/1181874/Hp-Designjet-Copier-Cc800Ps.html?page=1058
- **NÃO VERIFICADO (search snippet only).** HP doc c00014039 (815mfp/4200 error messages) says: "No scanner was found. Check that the scanner is powered on, and that the FireWire cable between the scanner and the touch screen is correctly connected at both ends. Then, press the Rescan button." The page body came back empty when fetched. https://support.hp.com/lt-en/document/c00014039
- **NÃO VERIFICADO (search snippet only).** Wide Image Solutions' 815mfp error-code page lists "03008 JetImage Software RIP – Device not available. Scanner not found." https://wideimageprinters.com/pages/error-codes-designjet-815-mfp-42-a0-printer-q1279a
- **FATO (newer Contex models, background).** In the WIDEsystem driver package, the low-level driver is `ctx_scan_2000.dll` / `ScanWing.dll`. Known scanners are stored in `C:\ProgramData\Contex\WIDEsystem\Settings.ini`, which can be edited by hand, and the DLL will not initialise without that file. Written about the IQ FLEX, so for the old FireWire line this is a dedução. Possibly useful when HP 3.0.1 and WIDEsystem are both installed. https://github.com/MerlijnWajer/contex-scanning
- **NÃO VERIFICADO.** Clube do Hardware threads where an on-board IEEE 1394 **host controller** shows Code 10 (Asus A8N-SLI, nForce 630M). This is generic PC FireWire trouble, not the scanner node, and the thread bodies did not load. https://www.clubedohardware.com.br/forums/topic/336396-problemadefeito-asus-a8n-sli/

## Other (camera/profile, equivalents, parts sources)

**Camera/profile error 30/40:** nothing found in Portuguese.

**Equivalents:** no Portuguese source adds model names beyond the brief.

**Contex channel in Brazil and Portugal**
- **FATO.** AKAD (Brazil) won Contex's 2010–2011 award for the highest sales growth among BRIC distributors. Contex Americas' president called AKAD "representantes dos produtos e soluções Contex no Brasil". (Archived copy, 10/10/2011.) https://web.archive.org/web/20251008105829/https://akad.com.br/blog/akad-recebe-premio-da-contex
- **Dedução.** AKAD's current homepage lists printers, cutters and lasers but no Contex scanners, and its old Contex blog URLs return 404. https://akad.com.br/
- **FATO.** Scansystem (Brazil) lists current Contex models (SD One+, IQ Quattro X, HD Ultra X, IQ Flex, Nextimage), with no mention of service for legacy models. https://www.scansystem.com.br/app.smart_equipamentos%26s=Scanner%26t=Grande%2BFormato%26m=CONTEX
- **FATO.** InterMédia Informática (Portugal) sells current Contex HD Ultra X 4250/4290 (price table dated 30/03/2026). https://intermedia.pt/scannerscontex.htm
- **FATO.** Fast Scan (SP) lists maintenance only for Kodak, Fujitsu, Avision, Panasonic, Microtek, Epson and microfilm scanners, not Contex or HP wide-format. https://fastscan.com.br/manutencao-em-scanners-profissionais/

**HP side in Brazil**
- **FATO.** Loja do Plotter (BR) gives these dates for the 815mfp (Q1279A): introduced May 2003, discontinued May 2006, HP support ended May 2011. https://www.lojadoplotter.com.br/blog/2018/01/plotter-linha-hp-designjet-815mfp-descontinuado.html
- **NÃO VERIFICADO (search snippet only, page now 404).** Intercompnet (Campo Belo, São Paulo, "desde 1996") had an "Assistência Técnica de Scanner HP" page listing "Recuperação de fonte interna", and a plotter page for out-of-warranty HP. Neither names the 815mfp or 4200. https://intercompnet.com.br/assistencia-tecnica-de-scanner-hp
- **NÃO VERIFICADO (search snippets; Mercado Livre blocked automated reading with reCAPTCHA / bot_blocked).** Only printer-side 815/800 parts appear:
  - "Painel Para Dsj 500 / 800 /815 / 4200 * Usado*" https://www.mercadolivre.com.br/painel-para-dsj-500--800-815--4200---usado/up/MLBU1976651353
  - "Fonte Hp Dsj 500 / 800" https://www.mercadolivre.com.br/fonte-hp-dsj-500--800/up/MLBU1470331283
  - "Scanner Lâmpada Cis Hp T2300 T2500 T3500 815mfp T1200 (Usado)". The 815mfp scanner is CCD with a fluorescent lamp, so the 815mfp in this title is probably wrong (dedução). https://www.mercadolivre.com.br/scanner-lampada-cis-hp-t2300-t2500-t3500-815mfp-t1200/up/MLBU3188366809
  - No hit for Q1278-60072, Q1278-60015, PPQ-1003D or "fonte de scanner" Designjet.

**International parts sources (only for context, not Portuguese)**
- **NÃO VERIFICADO (search snippets).** LPS Computer sells a refurbished Q1278-60072 PSU with no core return, and a refurbished Q1278-60015 FireWire board. https://www.lpscomputer.com/products/q1278-60001-designjet-815mfp-scanner-power-supply · https://www.lpscomputer.com/products/q1278-60015-designjet-815mfp-scanner-interface-board

## Searches run

Language: pt = Portuguese (BR unless noted), en = English. Tools: Firecrawl search, TinyFish search, WebSearch, Reclame Aqui via Alexandria.

1. pt: `"PPQ-1003D" fonte`
2. en/any: `"Q1278-60072"` (0 results)
3. pt: `"815mfp" scanner fórum`
4. pt: `scanner HP 815mfp não liga fonte` (WebSearch)
5. pt: `HP Designjet 815mfp scanner "código 10" firewire` (WebSearch)
6. pt: `scanner HP 4200 Designjet mercado livre` (WebSearch)
7. pt: `Contex Chameleon 36 scanner assistência técnica Brasil` (WebSearch)
8. pt: Mercado Livre direct listing pages `hp-815mfp`, `scanner-hp-designjet-4200`, `scanner-contex`, `fonte-scanner-hp-designjet` (blocked by reCAPTCHA / bot_blocked)
9. pt: `site:mercadolivre.com.br scanner hp 815mfp OR "designjet 4200" OR "cc800ps"`
10. pt: `site:mercadolivre.com.br scanner contex`
11. en: `"Q1278A" OR "Q1278-60015" OR "Q1278-60072" scanner`
12. pt: `site:olx.com.br scanner contex OR "hp 4200" OR "815mfp" OR "scanner a0"`
13. pt: `firewire "código 10" "o dispositivo não pode ser iniciado" scanner`
14. pt: `site:clubedohardware.com.br firewire "código 10"`
15. pt: `plotter scanner "HP 815" OR "HP 4200" OR "cc800ps" assistência técnica São Paulo`
16. pt: `scanner HP 815mfp defeito fonte não liga` (TinyFish, BR)
17. pt: `scanner contex firewire não reconhece windows plotter`
18. pt: `"scanner 4200" OR "815mfp" OR "cc800ps" scanner conserto`
19. pt: `scanner grande formato Contex manutenção conserto São Paulo`
20. pt: `Contex scanner distribuidor Brasil Vidar`
21. pt-PT: `digitalizador Contex fonte avaria Portugal plotter scanner HP 815`
22. pt: `FAN4803 fonte não parte`
23. pt: `fonte Mean Well não liga sozinha só liga desconectando conector carga mínima fórum eletrônica`
24. pt: `HP Designjet 815mfp scanner youtube`
25. pt: `site:clubedohardware.com.br scanner plotter HP 815 OR "designjet 4200" OR contex`
26. pt: `site:asterisco.com.br OR site:labdegaragem.com OR site:forum.eletronicatotal.com.br fonte "PPQ" OR "Mean Well" não liga` (0 results)
27. any: `"PPQ-1003"` (language pt; no Portuguese hits)
28. pt: `PPQ-1003D Mean Well Brasil comprar`
29. en: `Mean Well PPQ-1003 discontinued EOL replacement quad output`
30. pt: Reclame Aqui `815mfp`, `scanner contex`, `scanner firewire` (0 complaints each)
31. pt: `manutenção scanner de plotter HP Designjet scanner grande formato conserto placa fonte São Paulo`
32. pt: `assistência técnica plotter HP Designjet Rio de Janeiro scanner`
33. pt: `"Contex" scanner A0 usado vendo "Chameleon" OR "Cougar" OR "Magnum" OR "Crystal"`
34. pt: `"WIDEsystem" contex scanner instalação driver`
35. pt/en: `"cc800ps" OR "designjet 815" scanner erro "scanner não encontrado" OR "scanner not found"`
36. pt-PT: `site:zwame.pt OR site:forumpc.pt OR site:forum.zwame.pt scanner firewire contex OR plotter HP 815`
37. pt: `site:mercadolivre.com.br "4200" scanner designjet OR "815mfp" placa OR fonte`
38. pt: `scanner contex youtube conserto OR reparo OR manutenção "contex"` (youtube.com only)
39. pt: `site:mercadolivre.com.br "fonte de scanner" hp designjet` (0 results)
40. pt: `site:mercadolivre.com.br OR site:olx.com.br "q1278" OR "q1279a" OR "q1280a" OR "q1261a"`
41. pt: `"nenhum scanner foi encontrado" designjet OR firewire OR "tela sensível ao toque"`
42. pt: `HP Designjet 815mfp guia de referência do usuário scanner português pdf`
43. any: `"TSB43AA82" OR "IMDB01" OR "SUCF01" OR "GB67M" scanner` (no Portuguese hits)

## Not found

- Any Portuguese-language (BR or PT) forum thread, video, Reclame Aqui complaint or classified ad about the **PSU not starting** on the 815mfp / 4200 / cc800ps / Contex Cougar or Chameleon / Vidar Atlas, or about the PPQ-1003D / PPQ-1003-R4 / FAN4803 in this supply.
- Any Portuguese-language report of **FireWire Code 10** or "scanner não encontrado" on these scanners. The only Portuguese text is the HP cc800ps manual page quoted above.
- Any Portuguese source on the **camera/light-profile error 30/40**.
- Any Brazilian or Portuguese seller of **Q1278-60072**, **Q1278-60015** or **PPQ-1003D**. Mercado Livre could not be read directly (bot wall), so listings visible only to a logged-in human browser may have been missed.
- Any Brazilian or Portuguese repair shop that names the 815mfp, Scanner 4200, cc800ps or legacy Contex FireWire scanners as a serviced model.
- Nothing found on Hardware.com.br, Adrenaline, Tecmundo, Asterisco, Laboratório de Garagem or Eletrônica Total for these terms.
