# 38 — FireWire por USB ou Thunderbolt: existe adaptador que sirva?

## Resumo
1. **USB → FireWire para SBP-2: não existe.** Os cabos baratos "USB para 1394" não têm eletrônica; o único conversor ativo que existiu servia só para câmeras DV no XP e saiu de linha.
2. **Thunderbolt → FireWire funciona**, porque o Thunderbolt leva PCIe: o adaptador é um controlador FireWire de verdade. Há relato de scanner SBP-2 rodando assim no Windows 7 64 bits por Boot Camp.
3. O adaptador da Apple (MD464) saiu de linha em 2024. Em notebooks Intel de 12ª geração em diante, ele é bloqueado. A saída atual é uma **placa PCIe FireWire comum dentro de um case NVMe USB4/Thunderbolt**.
4. No macOS 26 Tahoe e mais novos, o FireWire parou de funcionar, até com adaptador.
5. Nada disso resolve o Código 10 sozinho: só troca o chip FireWire do lado do PC. Serve para ter estação moderna **depois** que o scanner funcionar em algum PC.

## Achados

### A. USB ↔ FireWire
- **FATO.** Um fabricante de cabos dos EUA diz que hoje não existe adaptador USB↔FireWire "universal". O único conversor ativo que existiu era para algumas filmadoras DV (Sony Handycam), só no Windows XP, e saiu de linha. Cabo "USB-FireWire" sem circuito não transfere dados e pode danificar equipamento. https://www.usbfirewire.com/tutorial-usbfirewire-adapter
- **FATO.** A Unibrain (citada no pedido) vende adaptadores FireWire só para PCI, PCIe e ExpressCard. Nada em USB. https://www.unibrain.com/
- **FATO.** Num teste, o mesmo conjunto (placa FireWire em case USB4) **não** funcionou numa porta USB 3.0 comum; só em USB4/Thunderbolt 3/4. https://www.youtube.com/watch?v=F8YYoUzCFk4 (Scott Schramm, 2025)
- **DEDUÇÃO.** O SBP-2 precisa que o PC seja um nó 1394 completo (transações assíncronas, leitura da Config ROM, login com ORB em memória do PC). Um conversor de vídeo DV só recebe fluxo isócrono. Não serve para o scanner.
- **IDEIA descartada.** Conversores "FireWire para USB" que existem (pontes Oxford etc.) vão no sentido contrário: fazem um disco FireWire/USB aparecer para o PC. Não fazem o PC USB falar com um aparelho FireWire.

### B. Thunderbolt ↔ FireWire (Apple MD464) no Windows
- **FATO (relato).** Scanner Imacon Flextight Precision II (SCSI) ligado por conversor FireWire→SCSI (um aparelho SBP-2) + adaptador Thunderbolt→FireWire da Apple, num MacBook Pro 2012 com **Windows 7 64 bits por Boot Camp**, funcionou. Precisou: voltar à pilha 1394 "legacy" do Windows e editar o INF do scanner para 64 bits. Às vezes, reiniciar com o scanner ligado. https://www.photo.net/forums/topic/436585-imacon-flextight-photo-with-windows-7-64bit/
- **FATO.** A Prism Sound (interfaces de áudio FireWire) diz que o adaptador da Apple é confiável, também somado ao adaptador Thunderbolt 3→2. Fala de Mac; para Boot Camp, a FAQ só manda instalar os drivers Boot Camp. http://www.prismsound.com/music_recording/products_subs/orpheus/orpheus_faq.php
- **FATO (relato).** Um mantenedor da pilha FireWire do Linux diz que o chip do adaptador é um LSI FW643 e que os drivers firewire-ohci/firewire-sbp2 funcionam com ele. Câmera FireWire funcionou assim no Linux, mas só ligada antes de iniciar o PC. https://askubuntu.com/questions/717646/connecting-firewire-scanner-to-thunderbolt-port
- **FATO (relato).** O adaptador da Apple saiu de linha no início de 2024 e ficou caro no mercado de usados. Em processadores Intel de 12ª geração em diante, o Windows deixou de aceitar adaptadores Thunderbolt 1/2 antigos (segurança). https://www.youtube.com/watch?v=F8YYoUzCFk4
- **NÃO VERIFICADO.** Lista oficial da Apple dizendo que o MD464 é suportado em Windows/Boot Camp. Não achei.
- **FATO (relatório 27).** Um Coolscan 8000 falhou igual numa placa VIA, num Mac e por Thunderbolt; o defeito era do scanner. Trocar o controlador não resolve defeito do lado do aparelho.

### C. Caminho atual: placa PCIe FireWire em case USB4/Thunderbolt
- **FATO (relato com demonstração).** Placa FireWire PCIe de desktop (~US$ 20) + adaptador PCIe x4→M.2 + case NVMe com USB4/Thunderbolt (~US$ 65), sem tampa. Num Dell com Intel 12ª geração e Windows 11 24H2, a filmadora DV foi reconhecida. O autor diz que também funcionou num Intel Core Ultra. https://www.youtube.com/watch?v=F8YYoUzCFk4
- **DEDUÇÃO.** Para o Windows isso é idêntico a uma placa PCIe interna. Vale tudo o que vale para placa: dá para **escolher o chip** (TI em vez de VIA) e usar a pilha legacy. Mas só testaram vídeo DV (isócrono), não SBP-2.
- **NÃO VERIFICADO.** Preço e oferta no Brasil de case NVMe **USB4/Thunderbolt** (não basta "USB-C 10 Gbps") e de placa PCIe com chip TI. Ver relatório 29 (placas TI no Brasil).

### D. macOS
- **FATO (relato com demonstração).** No macOS 26 Tahoe (set/2025) e no 27, filmadoras e discos FireWire pararam de funcionar, com adaptador Apple ou com placa no case USB4. As extensões continuam no sistema, mas não são ativadas. A Apple fechou o chamado como "funciona como projetado". Até o macOS 15 Sequoia funcionava. https://www.youtube.com/watch?v=YKVh9GJRTUI
- **DEDUÇÃO.** Mac novo com macOS atual não é estação para o 815mfp. O iMac branco antigo, com FireWire TI nativo, continua sendo o melhor "PC de teste" da CAMP.

## O que isso muda para a CAMP
1. **Não comprar nenhum "cabo/adaptador USB para FireWire".** Não funciona com o scanner.
2. **Não comprar o adaptador Thunderbolt da Apple** (caro, fora de linha, bloqueado em Intel novo). A CAMP não precisa dele: o iMac branco já tem FireWire TI nativo.
3. **Primeiro teste barato (custo zero):** Windows XP no iMac branco por Boot Camp (já previsto no registro de testes, linha 17). Se o Código 10 sumir ali, o problema é o chip VIA ou a pilha do PC, e aí vale comprar uma placa TI.
4. **Só depois que o scanner funcionar em algum PC**, pensar em notebook moderno: placa PCIe FireWire TI + case NVMe USB4/Thunderbolt, com Windows 10/11 32/64 bits e pilha legacy (relatório 37). Testar antes com um disco FireWire, que também é SBP-2.
5. Se o Código 10 continuar no iMac com Windows, nenhum adaptador vai ajudar: seguir pelos caminhos da placa de interface (IMEA/IMFA com USB 2.0, relatório 06) ou do Hawk por USB.

## Fontes
- usbfirewire.com, tutorial sobre adaptadores USB-FireWire: https://www.usbfirewire.com/tutorial-usbfirewire-adapter
- Unibrain, linha de produtos: https://www.unibrain.com/
- Scott Schramm, placa PCIe em case USB4 (2025): https://www.youtube.com/watch?v=F8YYoUzCFk4
- Scott Schramm, FireWire no macOS 26/27: https://www.youtube.com/watch?v=YKVh9GJRTUI
- Photo.net, Imacon no Windows 7 64 bits por Boot Camp + Thunderbolt: https://www.photo.net/forums/topic/436585-imacon-flextight-photo-with-windows-7-64bit/
- Prism Sound, FAQ Orpheus: http://www.prismsound.com/music_recording/products_subs/orpheus/orpheus_faq.php
- Ask Ubuntu, scanner FireWire por Thunderbolt: https://askubuntu.com/questions/717646/connecting-firewire-scanner-to-thunderbolt-port
- Relatório 27 desta pasta (Coolscan 8000) e `docs/pt-BR/hp815mfp-registro-de-testes.md` (linhas 17 e 31).
