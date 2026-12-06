# 54 – Roteiro: ligar o Hawk-Eye G36 por USB 2.0 (só leitura)

Pesquisa da madrugada de 6/dez/2026. Nada instalado, comprado ou enviado. Complementa o relatório 16 (não repete o que está lá).

## Resumo

1. O Hawk G36 (HC68A) tem USB 2.0 na placa IMG. Por USB, o Código 10 do FireWire sai do caminho (relatório 16).
2. Novidade: a Contex usa IDs USB fixos. **0CEF:0050** = scanner Contex normal, **0CEF:0051** = scanner Vidar, **0CEF:0000** = scanner **em modo boot**. Todos ficam no mesmo arquivo `ctxwia.inf`.
3. Isso dá um teste sem driver e sem gravar nada: ligar o cabo USB num PC com Linux em pendrive e rodar `lsusb`. O ID mostra se o firmware do scanner está rodando (0050/0051) ou parado no boot (0000).
4. Para usar de verdade: Windows XP SP3 32 bits (o mesmo do iMac branco serve) + WIDEsystem 3.6.3 em **.zip**. Não gravar firmware, não calibrar, não mexer em timer/energia.
5. O resultado separa três hipóteses da partida: placa não sai do reset (nada no USB), firmware parado (0000) ou scanner bom (0050/0051).

## Achados

### Identificação USB

- **FATO**: o banco de drivers Treexy lista, para o fabricante USB `VID_0CEF` (Contex): PID 0000 "Scanner in Boot Mode", 0050 "Scanner", 0051 "Vidar Scanner", 0052 "StarVRay", 0053 "HP Scanner", 0054 "Océ Scanner", 0055 "Wide Format Scanner". https://treexy.com/products/driver-fusion/database/id/usb/vid_0cef/
- **FATO**: o "Contex Scanner" tem dois IDs no mesmo driver: `USB\VID_0CEF&PID_0050` e `SBP2\CONTEX__&SCANNER_________&CMDSETID104D8`. INF `ctxwia.inf`, versão 4.4.0.49877 (jan/2013). https://treexy.com/products/driver-fusion/database/imaging-and-cameras/contex/scanner/
- **FATO**: o modo boot tem `USB\VID_0CEF&PID_0000` e, no FireWire, `SBP2\CONTEX__&SCANNER_BOOT____&CMDSETID104D8`. Mesmo INF. https://treexy.com/products/driver-fusion/database/imaging-and-cameras/contex/scanner-in-boot-mode/
- **DEDUÇÃO**: um Hawk com marca Contex deve aparecer como 0CEF:0050; um com marca Vidar (Nova 36e), como 0CEF:0051. Confirmar no próprio aparelho.
- **NÃO VERIFICADO**: se o `ctxwia.inf` da **3.6.3** (2009) já tem essas linhas. A versão confirmada é a 4.4.0 (WIDEsystem 4.x). O download do .zip foi bloqueado aqui (403 no proxy desta máquina; o relatório 02 diz que o .zip está no ar).
- **FATO** (firmware 6G_1094 do 815mfp, só leitura): há mensagens "USB2 chip NET2270 … found", "USB Scanner Device" e o erro "60-82: IMx, USB chip error". O nome da placa IMG **não** aparece nessa versão (o Hawk usa a versão 79, que não temos).
- **DEDUÇÃO**: no Hawk, o erro 60-82 seria o sinal de defeito do lado USB da IMG.

### Software e sistema

- **FATO** (relatório 16 e página da Contex): Hawk = WIDEsystem 3.6.3 build 26795, Windows 32 bits (2000/XP/2003/Vista). Firmware oferecido: v79 build 1345. https://contex.com/support/hawkeye/
- **FATO** (relatório 02): os links .exe da Contex dão "Access Denied"; usar `WIDEsystem363-26795.zip`.
- **FATO** (kit do repositório, `docs/pt-BR/kit-xp-imac.md`): o iMac branco já tem XP SP3 32 bits por Boot Camp. Ele tem portas USB 2.0.
- **FATO**: um usuário de SD3340 relata que o assistente do WIDEsystem disse "driver USB não instalado" e mandou instalar à mão pelo Gerenciador de Dispositivos (só o trecho da busca; a página não abriu aqui). https://www.reddit.com/r/techsupport/comments/1is7cgg/widesystem_software_cannot_detect_our_old_contex/
- **FATO** (guia de usuário Contex de USB): a instrução manda desligar e religar o cabo USB quando o assistente de instalação abre. https://contex.com/wp-content/uploads/2018/06/UG12198.pdf

## Roteiro (na ordem)

**Passo 0 – conferir o aparelho (5 min)**
- Etiqueta: modelo HC68A? Marca Contex ou Vidar?
- Tampa lateral direita: tem porta USB-B ao lado das duas FireWire? (relatório 16).
- Anotar a cor do LED Power e os LEDs piscando, como no relatório 16.

**Passo 1 – teste sem driver, com Linux em pendrive (IDEIA, 30 min, custo zero)**
- Qualquer PC com USB 2.0. Pendrive com Ubuntu "Experimentar" (não instalar).
- Ligar o scanner, esperar o autoteste, ligar o cabo USB direto no PC (sem hub).
- Rodar `lsusb` e `sudo dmesg | tail -30`. Procurar `0cef:`.
- `lsusb -v -d 0cef:` mostra os textos do aparelho. **Apagar o número de série antes de compartilhar.**
- Isso só lê o descritor USB. Não manda comando ao scanner.
- Repetir em partida boa e em partida ruim (a que precisa reconectar o conector).

**Passo 2 – Windows XP 32 bits no iMac (1 h)**
1. Entrar como Administrador.
2. Instalar o WIDEsystem 3.6.3 (.zip) **antes** de ligar o cabo. Reiniciar.
3. Ligar o scanner, esperar, ligar o USB.
4. Gerenciador de Dispositivos → Propriedades → Detalhes → anotar o ID de hardware.
5. Se não instalar sozinho: atualizar driver → escolher da lista → Dispositivos de imagem → Contex A/S → o modelo "(USB)" que bater com o ID.
6. Se a 3.6.3 não tiver o ID: tentar a 3.9.1 (.zip, já no kit). A 4.x traz o INF 4.4.0, mas a Contex avisa que pode recusar modelos sem suporte (kit, relatório 02).
7. Abrir o WIDEsystem. Fazer **SCANdump** logo de saída. Guardar em dois lugares. Não publicar (número de série).
8. Um teste de digitalização simples, sem mudar parâmetros.

**O que NÃO fazer**
- Não gravar o firmware v79 (só se um erro de firmware pedir, e depois do backup).
- Não rodar o Scanner Maintenance 2.1 (não tem perfil da câmera CBMA; relatório 16). Nada de "Erase Parameter Blocks".
- Não mudar timer, tempo ocioso ou energia no WIDEsystem nesta etapa: isso grava na memória do scanner. **DEDUÇÃO**, mas é barato evitar.
- Não mexer na chave Scanner ID do painel nem na chave DIP.

## O que o resultado diz

| O que se vê | Leitura provável |
|---|---|
| 0CEF:0050/0051 em toda partida boa | IMG e SUF ok. O FireWire era o problema só no 815mfp/PC VIA. Hawk utilizável já. (DEDUÇÃO) |
| Partida ruim: **nada** no USB | A placa não chegou a rodar firmware: reforça reset/ordem das tensões (3,3 V da LMF × 5,3 V da SMPS; relatório 16). (DEDUÇÃO) |
| Partida ruim: **0CEF:0000** (modo boot) | O carregador roda, mas o firmware principal não sobe. Olhar flash/parâmetros e chave DIP SW7. Fazer SCANdump antes de qualquer coisa. (DEDUÇÃO) |
| Nunca aparece, mesmo com scanner pronto | Porta USB não montada, cabo, ou defeito da IMG (erro 60-82 no painel/dump). (DEDUÇÃO) |
| Aparece, mas com erro no Gerenciador | Problema de driver/INF, não do scanner. Anotar o código e o ID. |

**Erro de câmera**
- Apagar ou renomear dumps velhos da pasta TEMP. Gerar um SCANdump novo por USB e conferir data e hora.
- Se o dump novo do Hawk citar câmera B (30-141), é artefato: o Hawk só tem câmera A (relatório 16).
- Se o erro sumir no dump novo, o "mesmo erro" era arquivo velho. (DEDUÇÃO)

## O que isso muda para a CAMP

1. **Primeiro o pendrive Linux** (passo 1). Custo zero, sem risco, e já responde se o Hawk liga "de verdade" na partida ruim.
2. Depois o XP do iMac com WIDEsystem 3.6.3 (.zip). Mesmo computador do teste do 815mfp; não precisa de PC novo.
3. Anotar sempre: ID USB, LEDs, partida boa ou ruim. Juntar isso às medições de tensão do relatório 16.
4. Se o Hawk funcionar por USB, ele vira a máquina de produção enquanto o 815mfp está na bancada.
5. Se a partida ruim mostrar "nada no USB" também no Hawk, a causa comum provável fica no reset da controladora (SUC/SUF), não nas fontes. Isso orienta o tema 49.

## Fontes

- Treexy, lista de IDs `USB\VID_0CEF`: https://treexy.com/products/driver-fusion/database/id/usb/vid_0cef/
- Treexy, "Contex Scanner" (PID 0050, `ctxwia.inf` 4.4.0.49877): https://treexy.com/products/driver-fusion/database/imaging-and-cameras/contex/scanner/
- Treexy, "Contex Scanner in Boot Mode" (PID 0000): https://treexy.com/products/driver-fusion/database/imaging-and-cameras/contex/scanner-in-boot-mode/
- Contex, página Hawk-Eye: https://contex.com/support/hawkeye/
- Contex, guia de usuário (instalação USB): https://contex.com/wp-content/uploads/2018/06/UG12198.pdf
- Reddit, SD3340 sem driver USB (só o trecho da busca): https://www.reddit.com/r/techsupport/comments/1is7cgg/widesystem_software_cannot_detect_our_old_contex/
- Relatórios desta pasta: 02-widesystem.md, 06-interface-usb.md, 16-hawk-g36.md
- Repositório: `docs/pt-BR/kit-xp-imac.md`
- Local (não publicar): `/home/claude/fw/out/fir_strings.txt` (mensagens USB/NET2270 e erro 60-82)
