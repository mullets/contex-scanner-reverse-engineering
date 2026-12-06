# Kit do Windows XP no iMac branco (Boot Camp) para o HP 815mfp (5/dez/2026)

Objetivo: ver se o scanner funciona num controlador FireWire Texas Instruments (o do iMac) sem Code 10. Se funcionar, o iMac vira a estação dedicada que manda os arquivos para o QNAP.

## O que instalar, na ordem

| # | O quê | Versão | Link | Observação |
|---|---|---|---|---|
| 0 | Teste no macOS antes de reiniciar no XP | — | `system_profiler SPFireWireDataType` e `ioreg -r -c IOFireWireDevice -l -w0`, 3 vezes com 10 s entre elas | Mostra se o scanner aparece com os valores certos e se some e volta a cada ~20 s. **Correção (relatório 34):** o macOS não faz login SBP-2 sem driver, então a falta de login no `ioreg` é o esperado e não diz nada. Apagar o número de série antes de compartilhar a saída. |
| 1 | Windows XP com Service Pack 3, 32 bits | SP3 | já instalado (conferir com `winver`) | Se ainda estiver no SP2: instalar o Boot Camp 2.1 **antes** do SP3 (exigência da Apple). |
| 2 | Boot Camp, drivers do Windows XP | 2.1 | https://support.apple.com/kb/DL830 | Só se faltar driver no XP. O FireWire usa o driver da própria Microsoft (1394 OHCI) e não depende do Boot Camp. |
| 3 | Boot Camp, atualização | 2.2 | https://support.apple.com/en-kz/106439 | Opcional; exige o 2.1 instalado. |
| 4 | Contex **WIDEsystem** | 3.9.1, build 38072 (abril/2011) | https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/widesystem/WIDEsystem391-38072.zip | Página: https://contex.com/support/g600-series/ (lista Windows XP 32 bits). Notas da versão: https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/widesystem/Release%20Notes/Version%203.9.1%20Build%2038072.pdf |
| 5 | Driver do scanner, escolhido à mão | — | Gerenciador de Dispositivos | Ver o passo a passo abaixo. |

Alternativa mais antiga, se a 3.9.1 não instalar no XP: WIDEsystem 3.6.3, build 26795 (janeiro/2009), da página da família Tx: https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/widesystem/WIDEsystem363-26795.zip

## Correções da madrugada de 6/dez (relatórios 01, 02 e 03 em research/noite-2026-12-06)

- **Use o .zip.** Os links .exe das páginas da Contex dão erro 403; os .zip funcionam.
- **Plano B:** WIDEsystem 4.3.1 (build 50307, jan/2013, ainda lista XP 32 bits); o banco de drivers mostra "HP Scanner (1394)" no `ctxwia.inf` 4.4.0.49877 de 2013, com o ID de hardware `SBP2\HP______&SCANNER_________&CMDSETID104D8`. Risco: a partir da 4.0 a Contex avisa que scanners sem suporte podem ser recusados pelo programa.
- **Antes de instalar, anote os IDs de hardware** do dispositivo no Gerenciador (Propriedades → Detalhes).
- **Trabalhe como Administrador** (no caso publicado de XP, as contas sem direito de administrador impediram a instalação).
- **Ordem recomendada pela HP:** instalar o software antes de ligar o scanner.
- **O que decide:** não basta o scanner aparecer na lista. O teste real é o login SBP-2 (sem Code 10 no Gerenciador, ou `sg_inq` funcionando no Linux; o `ioreg` do macOS não mostra login, ver passo 0).
- **Diagnóstico extra:** o `devcon stack` (Microsoft, KB 311272) mostra filtros e driver de cada dispositivo, antes de apagar qualquer coisa no registro.
- **Teste opcional depois:** Nextimage 1.7.0 sem chave (modo de teste), só depois que o WIDEsystem enxergar o scanner.

## Passo a passo do driver (método publicado no Copytechnet para o 815mfp/4200)

Fonte: https://www.copytechnet.com/forum/technical-forums/fax-printer-technical-discussion/hp/99971-how-to-install-an-hp4200-815mfp-scanner-on-windows-7 (escrito para Windows 7; no XP os menus têm nomes parecidos).

1. Instalar o WIDEsystem 3.9.1 e reiniciar. Se o programa abrir, fechar.
2. Ligar o scanner, esperar o boot, ligar o cabo FireWire no iMac.
3. Gerenciador de Dispositivos → "Contex hp815mfp IEEE 1394 SBP2 Device" → Atualizar driver.
4. Escolher instalar de um local específico → "Não pesquisar, escolher o driver" (lista).
5. Classe **Dispositivos de imagem** → fabricante **Contex A/S** → modelo **HP Scanner (1394)**.
6. Aceitar o aviso de driver não recomendado / não assinado.
7. Abrir o WIDEsystem: o scanner deve aparecer.
8. Teste de digitalização: o WIDEsystem traz drivers WIA; no XP, "Assistente de scanner e câmera" funciona com scanners CCD (é o nosso caso).

## O que NÃO fazer no XP

- **Não** atualizar firmware pelos pacotes da Contex: o firmware da página G600 (1.1.1) é de outra família; o nosso é 6G_1094 (família Tx).
- **Não** rodar calibração, nem gravar nada pelo Scanner Maintenance, sem o backup duplo.
- **Pode** usar o SCANdump do WIDEsystem: ele salva o conteúdo da memória não volátil do scanner num arquivo na pasta TEMP. Serve como cópia de segurança dos parâmetros. Não publicar o arquivo (pode conter número de série).

## Histórico relevante
- Código 10 no PC com controlador VIA; no iMac (TI) o scanner aparece na lista (registro de testes, linhas 15 e 17).
- Relato no Copytechnet (tópico 99935): outro dono teve tela azul com o driver genérico SBP-2 em XP/Vista/7 antes de achar o método acima.
