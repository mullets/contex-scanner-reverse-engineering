HP Designjet 815mfp — FireWire no Linux, 15/dez/2026 (13h44 às 14h17)

Resumo do que foi descoberto nesta sessão de bancada. Bancada: iMac com pendrive Debian live 13.8 (kernel 6.12.117, EFI32), controladora FireWire OHCI v1.0 em 0000:04:03.0, scanner HP 815mfp com a IMDB do Vagner reencaixada (corrigido em 14h22; o texto original dizia "IMDB própria"), mesmo cabo dos testes anteriores.

1. Conclusões em uma página
#	Conclusão	Grau
1	O scanner faz login SBP-2 completo no Linux e aparece como /dev/sg3 (tipo 6, scanner). Primeira vez num sistema operacional.	Fato
2	O login funciona com e sem quirks=8. As "melhorias 1394a" não são a causa de nada.	Fato
3	O login não depende do tempo desde o bus reset (funcionou a 0,2 s, 92 s e 437 s).	Fato
4	O scanner não responde a S400 (3 de 3 sondagens falharam) e funciona a S200.	Fato
5	A falha de login do boot (315–347 s) não se repetiu depois de recarregar o firewire_ohci. Causa desconhecida.	Fato + hipótese
6	As respostas pequenas do scanner (INQUIRY, REQUEST SENSE) chegam com o bit 0 dos bytes de posição par em zero. É fixo e determinístico.	Fato
7	Esse bit não é uma linha D8 simplesmente presa no barramento CPU ↔ chip FireWire.	Dedução forte
8	A hipótese "DMA físico do iMac não atende o scanner" está descartada.	Fato
2. Linha do tempo
Hora	O que foi feito	Resultado
13h25	modprobe firewire_sbp2 (driver carregado no boot, quirks 0x0)	6× evt_missing_ack a S200 (tl 05–0a) → failed to login to LUN 0000
13h44	modprobe -r firewire_ohci quirks=8 (3×)	Erro de digitação: -r só remove. O teste não foi aplicado; o driver ficou descarregado desde 1341 s
13h48	modprobe firewire_ohci quirks=8 debug=3	quirks 0x8; fw1 a S200; logged in to LUN 0000 (0 retries) aos 1705 s
13h51	od no INQUIRY guardado em sysfs	"Bontdx hp 805lfp 0067", comprimento 1Eh
14h02	Rede + sg3-utils + SSH; sg_inq 3×, sg_requests	INQUIRY idêntico 3×; REQUEST SENSE com FF FE FF FE
14h04	sg_raw … 00 00 00 00 00 00 (TEST UNIT READY)	SCSI Status: Good
14h08	Teste de volta: firewire_ohci sem quirks	quirks 0x0; login funcionou (2918 s)
14h13	Recarregar só o firewire_sbp2	Login funcionou (3010 s, 92 s após o bus reset)
14h16	Esperar 330 s e logar de novo	Login funcionou (3355 s, 437 s após o bus reset)
3. Login SBP-2
Fatos
Sessão com falha (boot): AT spd 1 … ffc1 -> ffc0, evt_missing_ack, BW req, fffff0010000 8,0 → ORB reply timed out, rcode 0x11 → failed to login. No console do scanner: ML_PFI_AGENT_WRITTEN → read empty MRF → TX_ERROR → MAN TX ERROR.
Sessões boas (4 seguidas): ack_complete na mesma escrita; status do scanner a S100 em 0001 0000 0000; logged in to LUN 0000 (0 retries).
Console do scanner no login bom: MANAGEMENT_REQ → AGENT_WRITTEN → ATX_DONE: REQUEST->GET_EUI64 → SBP LOGIN (ORB em FFC1 0000 7F9AC530, memória física do iMac) → status NO ADDITIONAL INFO → SCSI_REQ → cdb 12 00 00 00 24 00 → INQUIRY: 36 → SendData 36 → DTTEND → mrs GOOD.
Self-ID: PHY do scanner anuncia S400, 2 portas, contender. Gap count 63 → 5 em todos os carregamentos. Os logins bons aconteceram com gc=5 e S200, as mesmas condições da falha.
Sondagem de velocidade: AT spd 2 … evt_missing_ack, QR req, fffff0000400 em 1701 s (2×) e 2918 s. O Linux fixa o fw1 em S200.
Descartado hoje
quirks=8 / melhorias 1394a como causa da falha de login.
Gap count 5 como causa.
Tempo desde o bus reset como causa.
DMA físico da controladora do iMac não atender o scanner (o ORB estava em memória física e foi lido).
Não verificado
Por que a sessão do boot falhou. Hipótese: estado deixado pelo login do firmware EFI do iMac (visto no console às 13h17) antes de o sistema subir. O mesmo padrão read empty MRF / TX_ERROR apareceu no macOS e no XP em 8/dez. Teste: reiniciar o iMac e repetir.
Por que o Windows XP não manda o login. A explicação "por causa do 1394a" caiu junto com o quirks=8.
Por que S400 falha (camada física da IMDB, cabo ou a controladora).
4. O bit errado nas respostas
Fatos

INQUIRY (35 bytes lidos; idêntico em 4 leituras, por od e por sg_inq):

00  06 00 02 02 1e 00 00 11  42 6f 6e 74 64 78 20 20   ........Bontdx
10  68 70 20 38 30 35 6c 66  70 20 20 20 20 20 20 20   hp 805lfp
20  30 30 36 37                                        0067

REQUEST SENSE:

00  f0 00 0e ff fe ff fe 0f  00 00 00 00 fe ff 00 00   (resto 00)
Byte	Esperado	Lido	Origem do valor esperado
4	1Fh	1Eh	comprimento adicional no firmware (tratador 2C408)
8	43h "C"	42h "B"	"Contex"
12	65h "e"	64h "d"	"Contex"
20	31h "1"	30h "0"	"815mfp"
22	6Dh "m"	6Ch "l"	"815mfp"
sense 4, 6, 12	FFh	FEh	vizinhos ímpares vieram FFh
Todos os 18 bytes de posição par do INQUIRY têm bit 0 = 0. Bytes ímpares têm o bit 0 livre (11h, 6Fh, 35h, 37h).
A Config ROM, lida no mesmo dmesg, está certa: 436f6e74 65782020 = "Contex".
O Linux avisa INQUIRY result too short (35), using 36 por causa do 1Eh.
O que a análise do firmware já dizia (repositório, analysis/links/03-firewire-imdb-sbp2.md)
Dados pequenos ("SendData") entram na fila de transmissão do chip por PIO, pelos registradores A4h/A8h do TSB43AA82 (portas 0x1148/0x114C e 0x1150/0x1154), pelo barramento de 16 bits do processador. Rotinas em BD5F8 e BD64E.
Só a imagem ("SendImage") usa a porta de dados em massa (BDIO) do chip.
Vendor e product do INQUIRY vêm de strings de RAM em [0x4865E] e [0x48667].
Dedução
O bit errado é o bit 0 dos bytes 0 e 2 de cada quadlet, ou seja, D8 das duas metades de 16 bits escritas em A4h/A8h.
D8 funciona em outros acessos ao mesmo chip (leitura 0x1014 = C500h; Config ROM gravada com 43h e 65h corretos). Logo não é linha D8 presa no barramento.
A sugestão de medir os pinos BDIO8 (42) e BDIO0 (28) do chip estava errada para este sintoma e foi retirada.
Hipóteses que sobram (não verificadas)
Os bytes já saem errados da origem (memória onde o firmware monta a resposta).
Defeito interno do TSB43AA82, só na entrada da fila de dados (DTF).
Comportamento do próprio firmware na rotina de PIO. Nesse caso todo 815mfp responderia "Bontdx" e não seria defeito.
Não verificado
Se a revisão real é "0067" (os bytes 32 e 34 podem ter perdido o bit 0).
Se a imagem (caminho BDIO) tem algum erro.
O sentido PC → scanner.
Se o driver do Windows ou o WIDEsystem rejeita o scanner por causa da identificação. A identificação que o Windows usa para escolher o driver vem da Config ROM, que está certa.
5. Estado do ambiente
Pendrive Debian com 2 blocos ilegíveis (SQUASHFS error, blocos 0x45670800 e 0x29a299b8). apt update falha. sg3-utils 1.48 e openssh-server ficaram instalados; libc-bin não terminou de configurar. Refazer o pendrive antes da próxima sessão.
sg_turs -v não envia nada nesta instalação ("No SCSI command given"); usar sg_raw -v /dev/sg3 00 00 00 00 00 00.
Nada foi gravado no scanner. Só comandos de leitura: INQUIRY, REQUEST SENSE, TEST UNIT READY.
6. Comandos que funcionaram
sudo modprobe firewire_ohci debug=3        # carrega a controladora (sem -r)
sudo modprobe firewire_sbp2                # dispara o login
sudo dmesg | grep -i -E "added OHCI|created device|evt_missing|logged in|failed to login|Scanner" | tail -12
sudo sg_inq -H /dev/sg3                    # INQUIRY em hexadecimal
sudo sg_requests -H /dev/sg3               # REQUEST SENSE
sudo sg_raw -v /dev/sg3 00 00 00 00 00 00  # TEST UNIT READY
sudo od -A d -t x1z /sys/class/scsi_generic/sg3/device/inquiry
7. Próximos passos
Troca cruzada: instalar a IMDB do Rafael (scanner fora da tomada) e repetir sg_inq. "Contex" = defeito na IMDB do Vagner. "Bontdx" = placa principal ou comum às duas.
Ler no firmware as rotinas BD5F8/BD64E (PIO) e 2C408 (INQUIRY) para ver por onde os bytes passam e se o padrão pode ser do próprio código.
Reiniciar o iMac com pendrive novo e repetir o login logo após o boot, para testar a hipótese do estado deixado pelo EFI.
Não gravar firmware pelo FireWire enquanto o bit errado não estiver explicado.
8. Pendência do repositório

As entradas de hoje no hp815mfp-registro-de-testes.md foram escritas numa cópia local e não chegaram ao GitHub (sem permissão de escrita nesta conversa). A entrada das 13h44 que está no GitHub, "quirks=8 sem mudança (presumido)", está errada: o quirks=8 não tinha sido aplicado naquele momento.

Resolvido em 15/dez 14h20: as entradas foram registradas no GitHub e a linha das 13h44 foi corrigida.

## 9. Leitura do firmware (15/dez 14h30, imagem 6G_1094; o scanner roda 1335, NÃO VERIFICADO se o código é idêntico)

- **FATO** (HEX 39FC8, chamado pelo tratador do INQUIRY 2C408): a resposta é montada byte a byte na RAM: `[0]=06`, `[2]=02`, `[3]=02`, `[4]=1Fh` (imediato no código), `[7]=10h|01h` (+20h/60h conforme 551AC), vendor copiado em dwords de `[0x4865E]`, produto de `[0x48667]`. O 1Fh é constante do código: não vem de nenhuma tabela.
- **FATO** (HEX BD5F8 e BD64E): para cada dword `b0 b1 b2 b3` (ordem na memória) o código escreve primeiro `(b2<<8)|b3` na porta do registrador (palavra baixa) e depois `(b0<<8)|b1` em porta+4 (palavra alta). A sequência de XOR (`al = b3^b1`, depois `eax ^= x>>8`) dá exatamente `b2<<8|b3`: a troca de bytes está correta. O quadlet que o chip recebe é `b0 b1 b2 b3` em big-endian, como o 1394 exige.
- **DEDUÇÃO forte:** o firmware entrega os bytes certos ao chip; os bytes de posição par (b0, b2) passam pela metade alta do barramento, **D8–D15**, e o bit perdido é o **D8**. A hipótese "comportamento do próprio firmware" cai (para o 1094).
- **DEDUÇÃO forte:** a origem na RAM também é improvável: no barramento de 16 bits do 386EX os bytes de endereço par ficam em **D0–D7** da memória; um D0 da RAM com defeito travaria a CPU. E o 1Fh vem de um imediato.
- **Sobram:** (a) defeito interno do TSB43AA82 na entrada da fila DTF (registradores A4h/A8h); (b) D8 marginal (borda lenta, solda, conector J21) que só falha no ciclo de escrita da DTF, cujo tempo de amostragem pode ser mais apertado que o de outros registradores. Leituras (0x1014 = C500h, D8=1) e escrita da Config ROM (reg. FCh, "Contex" certo) funcionam.
- **Teste que separa:** troca cruzada da IMDB. Com a IMDB do Vagner, "Contex" → defeito na nossa IMDB (chip ou D8 do lado dela); "Bontdx" → lado da placa principal (D8 em J21/placa SUCF) ou comum às duas.
- **NÃO VERIFICADO:** o caminho dos pacotes de pedido/status (ATF, registradores 70h/74h/78h) também passa por PIO de 16 bits; se também perder D8, o byte 0 do bloco de status SBP-2 (campo len no bit 0) seria afetado, o que poderia importar para o Windows. O Linux não usa esse campo para o tamanho.
