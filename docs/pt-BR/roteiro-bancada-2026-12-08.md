# Roteiro de bancada — terça 8/dez/2026

Versão 1 (noite de 7/dez). Junta os 10 estudos de FireWire (research/firewire-2026-12-08/) e o começo da investigação da fonte (research/fonte-2026-12-08/, 15 estudos rodando; este roteiro será atualizado com eles).
Ordem: do mais barato e sem risco para o mais trabalhoso. Marque cada passo como feito e cole a saída do console no picocom.

## Regras que valem o dia todo
- Console: nunca começar linha com dígito, +, /, * ou -; nunca Enter em linha vazia; nunca `tr` com número ou com 3+ palavras.
- Backup duplo antes de qualquer gravação (PMB, saferam). Hoje **não é preciso gravar nada**: o sci=3 já está ligado e é o máximo útil.
- Fonte: rede elétrica e capacitor bulk podem matar. Abrir a fonte só desligada da tomada e com o bulk descarregado e medido.
- Não publicar o GUID (EUI-64). Ele aparece no `ioreg`, no `dmesg` e no console.
- Painel SKD sempre conectado na partida; não mexer na chave de ID.

## Bloco 0 — Preparação (15 min)
1. Notebook com picocom gravando: `sudo picocom -b 111607 -g console-2026-12-08.txt /dev/ttyUSB0`.
2. Backup em arquivo, digitando no console: `show trace levels`, `show pmb`, `show pmb 0`, `show pmb 1`, `show saferam`, `show status`, `show errors`, `show scsi status`.
3. Anotar a linha "WRITE CONFIG ROM 00" do boot (CRC do bus-info muda a cada boot? hipótese H5b).

## Bloco 1 — FireWire sem Windows: macOS + ioreg (custo zero, 20 min)
[fato, estudo 09] O macOS tenta o login SBP-2 sozinho com este scanner.
1. Cabo FireWire do scanner no MacBook 2011 (ou iMac em macOS). Scanner ligado, console gravando.
2. Esperar 2 min. No Terminal: `ioreg -p IOService -w0 -l -r -c IOSCSIPeripheralDeviceNub > ~/ioreg-scsi.txt` e `ioreg -p IOService -w0 -l -r -c IOFireWireSBP2LUN > ~/ioreg-lun.txt`.
3. No console do scanner, sem mexer no cabo: `inw reg 0x1018`, `inw reg 0x101c`, `inw reg 0x108c`, `inw reg 0x1088`, `inw reg 0x1074`, `inw reg 0x1064`, `inw reg 0x10c4`, `inw reg 0x10c0`, depois `show trace` e `show scsi status`.
4. Leitura:
   - Aparece nó SCSI tipo 6 com vendor/produto do scanner → login e INQUIRY funcionam pelo FireWire → Código 10 é do Windows.
   - Existe a LUN mas não o nó SCSI → login falhou também no Mac → problema no scanner.
   - Console com "SBP LOGIN" → o pedido chegou; sem nada e registradores no padrão (9008h, 0F00h) → o pedido não chegou ao chip.

## Bloco 2 — Outra porta FireWire da IMDB (10 min)
[relato, Chameleon Tx 36] uma porta morta dava o mesmo Código 10.
1. Trocar o cabo para a outra porta da IMDB (hot-swap do cabo é permitido).
2. Repetir o Bloco 1 (ou o "Ativar" no XP) e as mesmas leituras.

## Bloco 3 — No XP, coleta barata (20 min)
1. Cronometrar do "Ativar" até o Código 10 (na hora = erro devolvido; ~5 s = tempo esgotado).
2. Copiar o evento do sbp2port completo (aba Dados, em bytes).
3. Logo depois, as mesmas leituras `inw reg` do Bloco 1.
4. Gerenciador de Dispositivos: IDs de hardware e compatíveis; versão dos arquivos do driver.

## Bloco 4 — Fonte: medições sem abrir (45 min)
1. Partidas: 10 partidas seguidas com a PPQ, anotando quais partem sem replugar o J18 (planilha).
2. Tensões DC em partida boa nos pontos de teste da placa principal e na IMDB (+3,3V_A1, +5,0V_D1, R34, referência GND_T1).
3. Ripple com o DSO152 (ponta 1x, mola de terra no capacitor do ponto, acoplamento AC): 3,3 V e 5 V da IMDB, 12V_CAM, 5V_CAM, +5, +3. Foto da tela de cada um. Repetir com a ATX (A–B–A).
4. Antes de ligar o cabo FireWire: tensão AC entre o chassi do scanner e o do PC.
   (Os estudos 09, 10 e 14 de research/fonte-2026-12-08/ vão detalhar carga fictícia, ripple e captura da partida com o ESP32.)

## Bloco 5 — J21 e IMDB (30 min, tudo desligado)
1. Fotos de perto: J21 de frente com régua, conector da IMDB, verso da região do J21.
2. Limpeza com isopropílico 99% nos dois lados; encaixar e desencaixar 3–5 vezes; parafusar a IMDB nos 3 pontos.
3. Repetir o Bloco 1.
4. Opcional: modo diodo, ponta vermelha no GND, preta em cada solda do J21; comparar com outra placa principal (pino "OL" de um lado e ~0,5 V do outro = linha aberta).

## Bloco 6 — Linux no iMac (1 h, se os blocos 1–3 não fecharem)
Roteiro completo: research/firewire-2026-12-08/04-linux-imac-roteiro.md (DVD Debian 13.8 live, boot com Option, `modprobe.blacklist=firewire_sbp2 firewire_ohci.debug=3`, depois `modprobe firewire_sbp2`).
Ler: velocidade em "created device fwN … S400/S200/S100" e a resposta à escrita em `fffff0010000`.

## Bloco 7 — Câmera A (30 min, sem soltar parafusos de ajuste)
1. Conferir o O-ring (correia) do motor de ajuste vertical da câmera A, inteiro e no lugar.
2. Conferir o fio de costura acima da lâmpada central.
3. Foto da serigrafia J13–J16 ao lado do 1º conector.
4. Roteiro mecânico: research/noite-2026-12-07/04-cameras-alinhamento.md, seção 3.

## No fim do dia
- `set trace level sci 0` só depois dos testes de FireWire (1 gravação); `halt adjust off` só quando a costura estiver resolvida.
- Subir os arquivos do picocom, fotos e planilhas para o Git (GUID apagado).
