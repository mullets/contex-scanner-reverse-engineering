# HP Designjet 815mfp / Scanner 4200 (Contex) – "No scanner found" / Code 10 via FireWire
Pesquisa somente leitura, 2026-12-15. Nada foi baixado nem executado.

## Resumo
Na web não aparece nenhum relato de reparo **resolvido** para "No scanner found" com Code 10 em 815mfp/4200.
Os fios mais completos (Copytechnet 1588840 e HP Community 9241764) são do próprio caso da CAMP
(autor Rafael, São Paulo) e terminaram sem solução. O material útil vem de:
(a) relatos parciais de outros técnicos;
(b) os manuais de serviço da geração seguinte (4500/820mfp/T1100mfp);
(c) KBs da Microsoft sobre SBP-2/Code 10.

## FATOS (com URL)

### Relatos em fóruns
1. **Copytechnet 1588840**: tópico do próprio caso da CAMP.
   https://www.copytechnet.com/forum/technical-forums/fax-printer-technical-discussion/hp/1588840-issue-connect-with-hp-designjet-815mfd-scanner-scanner-4200?p=1589099
   - Kiran Otter (Service Manager) diz que Code 10 é problema de driver. Recomenda desinstalar o dispositivo, desligar o scanner, reiniciar e reconectar.
   - Ele também diz que os conectores FireWire são frágeis; no scanner dele, recuperou o contato calçando o conector com um cartão dobrado.
   - Sugere verificar o "smart card" na bandeja atrás da tira plástica frontal, que talvez defina a designação do modelo.
   - Sobre o LED amarelo fixo, acha que indica stitching de câmeras e que não impede a comunicação. A unidade dele também "parou de comunicar sem motivo claro".
   - Diz que existe versão USB da placa de comunicação. Cita os números Q1277-60004 (placa FireWire) e Q1278-60015 (possivelmente a placa USB, sem confirmação). Para peças, indica Wide Image Solutions / widescansystems.com.
   - Medições registradas no próprio post: trilho de 3,3 V lendo **2,9 V**; outro trilho em 5,5 V e depois 5,3 V.
   - O scanner **foi detectado num MacBook Pro 2011**, mas não há software para Mac.
   - LEDs observados: na placa principal, verde fixo e amarelo piscando devagar.
2. **Copytechnet 70307**: 815mfp que exibe "No Scanner found" (2010/2022, sem solução confirmada).
   https://www.copytechnet.com/forum/technical-forums/fax-printer-technical-discussion/hp/70307-hp-designjet-815mfp-wide-format-scanner-won-t-turn-on-help?p=1305043
   - O equipamento é internamente um Contex Chroma Tx 40".
   - Placas da esquerda para a direita, segundo Kiran citando o manual de serviço do Contex Cougar 36: SMPS (fonte), LME (lâmpada/motor), SUC (controladora), IMB (módulo de interface). As câmeras se chamam CBE e CBF.
   - Kiran acha que a principal (SUC) não estava dando boot. Diz que as fontes desses scanners são "notoriamente não confiáveis mesmo quando parecem funcionar" e recomenda trocar a fonte primeiro.
   - Ele já teve que calçar o conector FireWire com papel, e a placa acabou falhando. Sugere testar pela interface SCSI, se houver. Diz que a LPS (Tim) vende placa de interface FireWire.
   - Sintomas do Plotterguy: LED âmbar piscando em "04" e verde fixo em "05" na driver board. Na manutenção apareceram "SUA board error", "SCU board error" e "SCSI Status good".
   - Na segunda unidade dele, desconectar e reconectar a alimentação da placa principal da direita fez o console voltar.
3. **Copytechnet 99935**: 815mfp que funciona no PC original com Win2000, mas não em PC novo XP/Vista/7.
   https://www.copytechnet.com/forum/technical-forums/fax-printer-technical-discussion/hp/99935-hp-815mfp
   - O WIDEsystem não traz driver do scanner.
   - O SBP2port.sys dá tela azul.
   - A Contex sugeriu o driver "Crystal Tx 40", que não funcionou.
   - Funcionou por acaso com um HD antigo com Vista, mas não foi possível reproduzir.
4. **Copytechnet 90579**: 4200 "not recognized", sem solução. Kiran recomenda trocar o cabo e evitar que ele fique pendurado puxando o conector do lado do scanner.
   https://www.copytechnet.com/forum/technical-forums/fax-printer-technical-discussion/hp/90579-hp-designjet-scanner-4200-is-not-reconized?p=762123
5. **HP Community 9241764**: mesmo caso da CAMP (Code 10 no Win2000), sem respostas.
   https://h30434.www3.hp.com/t5/DesignJet-Large-Format-Printers-Digital-Press/Problem-with-DesignJet-815MFD-Scanner-4200-Device-Recognized/m-p/9241764
6. **HP Community 5486163**: a HP não fornece mais o driver. O CD é o Q1279-61001. Um funcionário da HP diz que, sem o touch panel original, a licença do software deve ser pedida à Contex.
   https://h30434.www3.hp.com/t5/DesignJet-Large-Format-Printers-Digital-Press/Designjet-4200-wide-format-scanner-drivers/m-p/5486163
7. **Océ TDS 450** (Contex OEM), Copytechnet 116858: o scanner fica preso em "Connecting to controller". Trocar o cabo e a porta não resolveu; sem solução.
   https://www.copytechnet.com/forum/technical-forums/copier-technical-discussion/other-copier-brands/116858-oce-tds-450-scanner
   Ver também https://community.usa.canon.com/t5/Production-Printing/Oc%C3%A9-TDS450-How-to-set-up-on-Windows-XP/m-p/523052 (sem solução).

### Manuais
8. **Guia do usuário do 815mfp, "no scanner was found"**: verificar se o scanner está ligado, verificar o cabo FireWire e apertar Rescan.
   https://www.manualsdir.com/manuals/89638/hp-815mfp.html?page=55
9. **Manual de serviço do 4500 scanner/4500mfp/820mfp/T1100mfp** (geração seguinte, Contex; não é o 815).
   https://manualmachine.com/hp/designjet4500/7310655-service-manual
   https://manualmachine.com/hp/designjet820mfp/9480590-service-manual/
   - Fluxo "No scanner found": o scanner inicia normalmente? → os cabos USB/FireWire estão conectados ao scanner e ao PPC? → o Rescue Disk/System Recovery foi rodado? → **trocar o cabo de interface e depois a Interface Board**.
   - 100-3061, Interface Board: rodar SCANtest 6 teste 7 e depois trocar a placa.
   - 100-600xx, Communications Interface Error: verificar os cabos até a Main Electronics Board e a Interface Board, rodar SCANtest 6 teste 7, trocar a Camera Board e depois a Main Electronics Board.
   - LEDs de diagnóstico incluem "Error on Interface Board", "Error on Main PCA" e "Invalid Scanner ID setting". A tabela de padrões está ilegível na versão online.
   - Números de peça (4500): Interface Board **Q1277-60004**, Main Electronics **Q1277-60003**, Camera Board Q1277-60002, fonte Q1261-60001, Firewire Connector Cover Q1277-60028.
   - Para gravar firmware, o scanner tem que estar ligado direto por FireWire/USB e é preciso apertar "rescan bus".
10. **Contex Technical Overview**: todos os modelos da linha Tx/XL têm FireWire mais uma segunda interface, SCSI nos Tx 36" e USB2 nos XL 42". A interface SCSI é Ultra SCSI 8-bit Narrow.
    https://manualzilla.com/doc/7248761/technical-overview
11. A página de service information da Contex é protegida por senha.
    https://contex.com/support/service-information

### Windows / SBP-2
12. **MS KB894480** (XP SP1/SP2): dispositivos 1394 podem não ser detectados na inicialização e o Device Manager mostra **Code 10**. Causa: enumeração incorreta depois do reset de barramento. O hotfix atualiza o Sbp2port.sys.
    https://ftp.zx.net.nz/pub/archive/ftp.microsoft.com/MISC/KB/en-us/894/480.HTM
13. **MS KB904412** (XP SP2): dispositivos SBP-2 param de responder ou somem; há hotfix.
    https://mcpmag.com/Articles/2005/10/07/Windows-XP-SP2-Hotfix-Posted-for-SBP2-Problem.aspx

### Peças / eBay
14. Q1279-60034, placa FireWire mais riser do PPC (o painel PC do 815). Trata-se do lado do PC, não do scanner.
    https://store.emprgroup.com.au/p-294306-q1279-60034.aspx
    Não encontrei anúncio no eBay de IMB/placa de interface do 815/4200.

### Lacunas
- Não encontrei boletim de serviço HP (c00xxxxx) específico. Os documentos c03963962 e c00123715 aparecem nas buscas, mas hoje abrem vazios.
- Não encontrei relatos relevantes em fóruns russos, poloneses ou espanhóis.
- O manual de serviço do 815/4200 ("bigcoco/bcc4" no servidor barrister.com) dá 404 ou erro de acesso.

## DEDUÇÕES (não verificadas)
- **D1. O ponto da falha.** No caso da CAMP, o Code 10 aparece e o Mac enxerga o scanner. Então a PHY/link da IMDB responde: houve leitura da Config ROM e o dispositivo foi enumerado. O que falha é o login SBP-2, que depende do firmware na controladora (SUC/placa principal) responder pelo barramento interno IMDB↔SUC. Com cabo e IMDB já trocados, os suspeitos passam a ser a SUC (boot incompleto ou firmware), o barramento/conector entre IMDB e SUC, e a alimentação.
- **D2. Trilho de 3,3 V.** A leitura de 2,9 V registrada no post está abaixo da faixa típica de 3,0–3,6 V de PHYs e links 1394 da TI e de lógica 3,3 V. Isso permitiria uma enumeração parcial com falha em transações maiores. Coincide com o alerta de Kiran sobre fontes "que parecem boas". Se isso já foi resolvido no recap da fonte, desconsiderar. **Conferir no registro do repositório.**
- **D3. LEDs da placa principal.** Verde fixo com amarelo piscando lento pode ser um código de estado da SUC. Vale comparar com os "04/05" relatados no tópico 70307 e com a tabela de LEDs da SUC no manual do Cougar/Chroma Tx.
- **D4. Peça de outra geração.** A Q1277-60004 é a Interface Board do 4500. Não há confirmação de que sirva no 815/4200, que é da geração Chroma/Crystal Tx40.
- **D5. Caminho alternativo por SCSI.** Se a unidade tiver porta SCSI (Tx 36" tem; o Tx40 do 815 não foi confirmado), ela daria um caminho que não depende da IMDB/FireWire e ajudaria a separar a culpa entre IMDB e SUC.
- **D6. Hotfixes do XP.** No PC com XP, vale confirmar se o Sbp2port.sys tem os hotfixes KB894480/904412 (devem estar incluídos no SP3). Como o mesmo sintoma ocorre no Win2000 e em outro PC/placa, uma causa só de driver é pouco provável.
