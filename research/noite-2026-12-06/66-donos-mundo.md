# 66 — Donos no mundo de HP 815mfp / 4200 / Contex Tx (global-owners)

Pesquisa de 6/dez/2026 (madrugada). Só leitura. Ninguém foi contatado, nada foi postado.

## Resumo

- A comunidade ativa é **pequena e já está mapeada**. No mundo inteiro, **ninguém publicou** uma solução para o Code 10 com placa VIA nem para o "só liga reconectando". As duas receitas que funcionaram (driver forçado e XP no PC do painel) são do **pgodfrey** e já estão no repositório.
- **Pessoas certas para consultar:** pgodfrey (driver), Kiran Otter (PC do painel, recuperação, peças), BobVA69 no Reddit (está restaurando um Chameleon Tx 36 **neste momento**, pelo SCSI, e cita o 815mfp), Axotopia (Open.NEXT).
- **Novo 1:** um vendedor do eBay (EUA) anuncia a **placa FireWire PCI do PC original do 815mfp/4200**, "testada", por US$ 100. É a única fonte achada para saber qual chip a HP usava.
- **Novo 2:** a **Reprotec** (Reino Unido) diz atender Chroma/Crystal Tx 40, Chameleon/Cougar Tx 36 e Hawk-Eye G36, e instalar o software no XP até o 10. É uma empresa com técnicos que conhecem a família.
- Reddit, VCFed, Vogons, EEVblog e Badcaps: **nada útil** além do que já se sabia.

## Achados

### A. Pessoas (já conhecidas, com o que cada uma sabe)

| Quem | Onde | O que sabe | Ativo? |
|---|---|---|---|
| **pgodfrey** | Copytechnet | Fez o 815mfp funcionar no Windows 7 64 bits forçando "Contex A/S → HP Scanner (1394)" com o WIDEsystem 3.9.1 da página G600 (2015). Pôs XP no PC do painel (2016). Usou a placa FireWire do PC original. | Postou no tópico 90383 em 2022 (relatório 01) |
| **Kiran Otter** | Copytechnet ("Service Manager", mais de 1.100 posts) e um canal no YouTube com 7 vídeos | Recuperação do PC do painel (também em VM), fragilidade do conector FireWire, correia de o-ring, lâmpada, tópicos do Rafael de 2024 e 2026 | Sim. Posta sobre DesignJet T2300/Z3200 em 2022+ |
| **Plotterguy** | Copytechnet | Relatou em jan/2023 o mesmo sintoma: só liga reconectando a energia da placa principal. **Sem desfecho.** | Último post conhecido: 2023 |
| **BobVA69** | Reddit (r/ScanSnap e r/printers, out/2026) | Restaurando um Contex Chameleon Tx 36+ (GL67D). Pelo SCSI, num XP dedicado, o WIDEsystem e o Scanner Maintenance reconhecem o scanner. Procura a folha de calibração 6779D126 e põe "HP 815mfp" no título. Em outro post, duas placas FireWire PCIe (TI atrás de ponte ASMedia) travaram o POST de um OptiPlex 7010. | Sim, out/2026 |
| **Axotopia** | Reddit e GitHub | Autor do Open.NEXT (HD Ultra). Respondeu ao BobVA69 em 1/nov/2026. | Sim, nov/2026 |

- **FATO:** fontes na seção Fontes. O detalhe de cada um já está nos relatórios 01, 02, 21, 50 e em `research/equivalentes-erros/09-ingles-rebrands.en.md`.
- **DEDUÇÃO:** o BobVA69 é o dono **mais parecido** com a CAMP: mesma família (IMDA, SCSI + 1394), mesma época, e ele está mexendo nisso agora. Mas ele usa SCSI, não FireWire. Não tem resposta para o Code 10.
- **NÃO VERIFICADO:** se o Plotterguy do Copytechnet é a mesma pessoa que usa "plotterguy" em artigos do LinkedIn. Não dá para afirmar; não usar.

### B. Novo: a placa FireWire do PC original à venda

- **FATO:** anúncio eBay 257196652734, "HP DESIGNJET 815 MFP 4200 firewire PCI card working". O vendedor (segamodel2, Torrington, Connecticut, EUA) escreve que é uma placa testada para os scanners 815 e 4200, para o PC. Preço US$ 100 + US$ 10 de frete nos EUA. **Contradição:** a condição marcada é "para peças ou não funcionando". https://www.ebay.com/itm/257196652734
- **FATO:** as descrições automáticas das fotos falam de uma placa verde com dissipador e de uma placa prateada com dissipador e conector azul. As fotos não puderam ser abertas daqui (o proxy bloqueou), então **o chip não foi identificado**.
- **DEDUÇÃO:** uma placa FireWire com **dissipador** e "conector de energia" é estranha para um controlador OHCI comum. Pode ser uma placa combinada (FireWire + USB) ou o anúncio pode juntar fotos de peças diferentes. Ver as fotos resolve.
- **IDEIA (teste barato, grátis):** o Rafael abre o anúncio no navegador e amplia as fotos para ler o chip (TI TSB12LV26/TSB43AB22, Agere FW323, NEC uPD72874, VIA VT6306...). Se o chip **não** for VIA, isso reforça a linha do relatório 27 (VIA problemático com SBP-2) e diz **qual chip a HP homologou**. Não precisa comprar. Comprar só por canal brasileiro (regra 6), então este anúncio vale como **informação**, não como compra.

### C. Novo: empresa que ainda atende a família Tx

- **FATO:** a Reprotec Ltd (Hungerford, Reino Unido) diz que conserta e dá suporte a scanners Contex e também "OCE, HP e outros baseados em Contex". A lista de modelos antigos inclui Chroma Tx 40, Crystal Tx 40, Chameleon Tx 36, Cougar Tx 36, Premier Tx 36 e Hawk-Eye G36. Diz que instala o software no XP, 7, 8, 8.1 e 10, e que "na maioria dos casos" migra um sistema antigo para o 7, 8 e até o 10. https://www.reprotec-ltd.com/contex
- **DEDUÇÃO:** o atendimento presencial é só Reino Unido e Irlanda. Para a CAMP, o valor é técnico: uma consulta paga ou uma pergunta direta (que chip FireWire usam, se já viram Code 10 com a família Tx, se migraram um Tx 40 para o Windows 10).
- **NÃO VERIFICADO:** se eles têm peças da família Tx (IMDA, SUC) em estoque. A página fala de "boa seleção para os modelos antigos", sem lista.

### D. Outros achados menores

- **FATO:** a PlotterPRO (EUA) publicou em 2009 um vídeo de demonstração do 815mfp. O apresentador se identifica como Jason Ake. A empresa vendia Contex novos e recondicionados e fazia serviço. https://www.youtube.com/watch?v=Y-n3OwLbgJ8 — **DEDUÇÃO:** uma revenda que conheceu o 815mfp; pouco provável que ainda tenha peças.
- **FATO:** r/sysadmin (2021): uma empresa comprou um Contex usado sem licença do Nextimage e procurou alternativas. Sem solução, e um terceiro perguntou depois se tinham conseguido. https://www.reddit.com/r/sysadmin/comments/mbn3w4/contex_large_format_scanner_software_alternatives/
- **FATO:** busca no Reddit por "815mfp" (posts e comentários): nenhum resultado sobre o scanner além do BobVA69. Busca no VCFed, Vogons, EEVblog e Badcaps: nada sobre Contex/815mfp.
- **FATO:** no fórum da HP, os tópicos sobre o 4200/815mfp (5484238, 8825794, 6127293, 6152105, 9241764) já estão nos relatórios 02 e 21. O 9241764 é o do próprio Rafael.

## O que isso muda para a CAMP

1. **Grátis, hoje:** abrir o anúncio eBay 257196652734 e ler o chip nas fotos. É a única pista pública de qual placa FireWire a HP usava no PC do painel.
2. **Pergunta ao pgodfrey (se o Rafael quiser, por mensagem privada no Copytechnet):** "qual chip tinha a placa FireWire do PC original que você usou no Windows 7?". Ele é o único com receita comprovada fora do PC original.
3. **Contato natural com o BobVA69:** ele procura a folha 6779D126, e a CAMP tem um 815mfp da mesma família. Trocar fotos e medidas da folha (sem número de série, regra 5) em troca de experiência. Ele também testou placas FireWire num PC moderno e pode contar o que deu certo depois.
4. **Reprotec como consulta técnica paga**, se as frentes 27 (VIA), 29 (Pi com FireWire) e 37 (pilha legacy) não resolverem o Code 10. Perguntar que placa e que Windows eles usam para a família Tx.
5. **Partida ("só liga reconectando"):** não há ninguém no mundo com solução publicada. O tópico do Plotterguy (2023) continua sem desfecho. Quando a CAMP achar a causa, **publicar o resultado** no tópico 70307 e no repositório: a CAMP passa a ser a referência.
6. **Parar de procurar donos em Reddit/VCFed/fóruns de eletrônica:** as buscas não acharam mais ninguém.

## Fontes

- Copytechnet 99971, 99935, 105925 (pgodfrey), 90383 (Kiran, Plotterguy, pgodfrey), 70307 (Plotterguy): ver relatório 01 e `research/foruns/README.md`.
- Kiran Otter, perfil no fórum (exemplo): https://www.copytechnet.com/forum/tech-support/hp/164083-designjet-z3200-photo-44in ; canal: https://www.youtube.com/user/KiranOtter
- Plotterguy, perfil: https://www.copytechnet.com/member/319646-plotterguy
- BobVA69 (Reddit): https://www.reddit.com/r/ScanSnap/comments/1wzqn46/looking_for_photos_and_a_few_details_on_a_contex/ ; https://www.reddit.com/r/printers/comments/1wzqofr/looking_for_photos_and_a_few_details_on_a_contex/ ; https://www.reddit.com/r/SleepingOptiplex/comments/1wki8wc/dell_optiplex_7010_tower_project_reverse/
- Axotopia: resposta no tópico do BobVA69 acima ; https://github.com/Axotopia/contex_scanner_open
- Placa FireWire do 815mfp/4200 (eBay): https://www.ebay.com/itm/257196652734
- Reprotec Ltd: https://www.reprotec-ltd.com/contex
- PlotterPRO, vídeo de 2009: https://www.youtube.com/watch?v=Y-n3OwLbgJ8
- r/sysadmin 2021: https://www.reddit.com/r/sysadmin/comments/mbn3w4/contex_large_format_scanner_software_alternatives/

## Conferência das fotos do anúncio eBay 257196652734 (sessão principal, 06/12/2026, pelo Chrome do usuário)
- **FATO (foto 2):** a etiqueta no verso da placa diz "1394VS — Made in Taiwan".
- **FATO (fotos 1 e 3):** 3 portas no espelho, conector de força de 4 pinos na placa e um único chip grande QFP. O texto do chip está quase todo coberto por um adesivo "yes — It runs with NetWare".
- **NÃO VERIFICADO:** o fabricante do chip. A lateral do chip aparece, mas não dá para ler na resolução das fotos. Não dá para dizer se é TI, VIA ou NEC. Para saber, seria preciso pedir ao vendedor uma foto do chip sem o adesivo.
