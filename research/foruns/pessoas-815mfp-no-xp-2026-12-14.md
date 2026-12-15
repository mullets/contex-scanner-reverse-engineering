# Pessoas que fizeram (ou tentaram) o 815mfp / 4200 funcionar no Windows XP — levantamento de 14/dez/2026

Só leitura; ninguém contatado. FATO = lido na página; NV = não verificado.

| Quem | Onde | O que fez | Resultado |
|---|---|---|---|
| **pgodfrey** (Phil) | Copytechnet 105925 (mar/2016) https://www.copytechnet.com/forum/technical-forums/fax-printer-technical-discussion/hp/105925-designjet-815mfp-designjet-4200-touchscreen-pc | Pôs XP no **próprio PC do painel** (PIII 850 MHz, 256 MB); tela de toque com driver ELO serial 5.5.3; recomenda desligar as atualizações automáticas | FATO: "scanner maintenance and scanning works perfectly". Também fez funcionar no Win7 64 forçando "HP Scanner (1394)" (já no repositório). Como passou o software do scanner para o XP: não detalhou (NV: talvez o CD "Windows XP based" da HP) |
| **Kiran Otter** | Copytechnet 1588840 (o tópico da CAMP) | Ofereceu: "se você tiver um PC XP antigo com FireWire, posso mandar os discos WideImage, que incluem o driver do scanner" | FATO: oferta feita (~2024). NV: se ainda tem os discos |
| **rubensanchez01** | HP Community 8064309 (mai/2021) https://h30434.www3.hp.com/t5/DesignJet-Large-Format-Printers-Digital-Press/HP-Designjet-4500-Scanner-Upgrade-terminal-to-Windows-10/m-p/8064309 | Diz que usou a "HP XP scanning version" do DJ4200 | Funcionou no XP; não funcionava no Windows 7 (driver incompatível). Diz que "pode estar enganado" |
| **HP (oficial)** | c00700915 / c00700927 / c00700971 / c00700957 | CD "HP Designjet Scanner Software – Windows XP based" (2006, versão única, só inglês, "AS IS"): instalar XP + SP2 na 1ª partição do painel, não mexer em D:\Images, depois o CD | Sem download conhecido; PN provável Q1279-61001 (ver 21-hp-arquivado) |
| 610bob, rellertjr2000, vnprasad | HP Community 5484238 / 5601535 (2016) | Pediram drivers para XP (PC original morto) | Ninguém ofereceu cópia; funcionário HP: "não há drivers, procure a Contex" |
| anônimos | driveridentifier.com | PCs Dell OptiPlex 745 (Win7) com o dispositivo "hp 815 mfp (1394)" e OptiPlex 780 com "hp scanner 4200" instalados | FATO: o INF da Contex com esses IDs existiu instalado em PCs comuns. Sem contato possível |
| (Contex Tx 40) | Experts-Exchange 28696957 (2015) | Crystal/Chroma Tx 40 no "XP Mode" do Win7 | Não reconheceu (VM sem FireWire) |

## Dedução
- Os dois casos de sucesso real no XP (pgodfrey e rubensanchez01) usaram o **PC do painel original com XP** (provavelmente com o CD "Windows XP based" da HP ou os discos do Kiran), não um PC qualquer com driver genérico.
- Contatos úteis: **pgodfrey** (perguntar de onde veio o software do XP e qual placa FireWire) e **Kiran Otter** (oferta dos discos WideImage, no próprio tópico da CAMP). Os dois exigem conta/mensagem no Copytechnet, que o Rafael já tem.

## Resposta do Kiran Otter (Copytechnet, recebida na noite de 14→15/dez)
- FATO: mandou o link de uma pasta compartilhada no Google Drive (link não reproduzido aqui: pasta privada de terceiro; material de fornecedor não se publica). Conteúdo listado:
  - `Wide System Software.7z` (5,7 MB, out/2016) e `Wide System Tools.7z` (22,7 MB, out/2016) — segundo ele, "os dois zips são os CDs";
  - `WIDEsystem391-38072.exe` (22,9 MB), `WIDEimage3012-26102.exe` (16,5 MB), `ScannerMaintenance242-44461.exe` (17 MB) — "exes soltos", ele não lembra para quê.
- FATO: a placa FireWire dele era uma **Adaptec PCMCIA** (modelo não lembrado). Ele se aposentou e não mexe nisso há muito tempo.
- DEDUÇÃO: são os CDs da Contex/WIDEsystem (não o recovery HP). O WIDEsystem 3.9.1 é o mesmo que o pgodfrey usou para forçar "HP Scanner (1394)" no Win7. Falta abrir os .7z (só leitura) e procurar o INF com `CMDSETID104D8` / `HP_815MFP`.
- Nada baixado ainda (aguardando aprovação do usuário).
- 15/dez 07h25: agradecimento enviado ao Kiran (mensagem privada), dizendo que vamos testar e retornar. Ainda **não** contamos a ele nem no tópico 1588840 (parado em nov/2024) o achado da fonte de 14/dez (3,3 V da ATX → liga de primeira).
- 15/dez 07h25: **post #10 publicado** no tópico 1588840 (a pedido do usuário, "Posta lá"): atualização da fonte (trocas feitas sem efeito; 3,3 V da ATX → liga de primeira sempre; defeito no regulador mag-amp do 3,3 V da PPQ; pico de 3,84 V sem carga; a PPQ do Vagner faz igual) e do FireWire (Código 10 continua; IMDB e cabo trocados; vamos testar os discos do Kiran no XP). Sem serial/GUID.
- 15/dez 07h28: a pedido do usuário, os 5 arquivos do Kiran foram baixados (zip da pasta, 88 MB) para o Mac mini do usuário em `~/Downloads/Kiran Otter - software 815mfp/HP/` (o zip original ficou na mesma pasta). Nada foi executado. Não publicar no repositório (material de fornecedor). Próximo: abrir os .7z (só leitura) e procurar o INF com `CMDSETID104D8`/`HP_815MFP`.
