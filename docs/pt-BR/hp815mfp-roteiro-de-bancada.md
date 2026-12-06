# HP Designjet 815mfp: roteiro de bancada

**Regra:** só observar e medir. Não grave, apague nem calibre nada. Fotografe antes de mexer.

Três perguntas que esta sessão precisa responder:
1. A partida difícil vem da fonte, do conector J18 ou da rampa dos trilhos?
2. O defeito de câmera é Ready 2x (placa de câmera, 40-xx) ou Wait 2x (30-141, perfil de luz)?
3. O scanner fala FireWire direito (problema do Windows) ou não (problema do scanner)?

## 0. Material e segurança

Levar: osciloscópio com pontas 10x e mola de terra curta, multímetro, Mac com FireWire nativo, cabo FireWire 6-6 curto, celular em tripé, álcool isopropílico, pano sem fiapos.

- Meça só o **secundário** da fonte, clip de terra num pad GND confirmado por continuidade. Nunca o primário (cerca de 400 V).
- Fonte aberta: tire da tomada, espere 5 min, descarregue o capacitor primário com resistor de 10 kΩ 5 W, confirme 0 V.
- Um instrumento por vez: testes de osciloscópio com o Mac desconectado, testes do Mac sem osciloscópio. Conecte o FireWire com tudo desligado.
- Autotransformador não isola. Se precisar tocar no primário, transformador de isolamento.
- **Nunca ligue a placa principal sem o painel SKD original conectado** (relatório 69 da noite de 6/dez). O firmware compara a chave de ID lida do painel com a guardada e, se forem diferentes, grava valores padrão, o que apaga stitching e calibração. Também não use o painel de outro scanner. **Confirmado no firmware (relatório 79):** o erro 147 não impede a gravação. Painel com mau contato tem o mesmo efeito, inclusive nos reencaixes do J18. Em toda partida, confira no console a linha "Switches: KBD: 1Bh". Se aparecer outro valor, o erro 147 ou "Using stored KBD switch setting", desligue e confira o cabo do painel. Console mudo = nada gravado; quando a mensagem "keyboard switch has changed" aparece, já é tarde. No emulador (relatório 81), chave 1Ah apagou o PMB e a calibração; chave 00h deu erro 147, manteve a calibração, mas regravou uma cópia do PMB na flash. Nenhum dos dois casos é seguro.
- Antes de cada sessão, salve como texto a saída de `show pmb` e `show saferam` (comandos da lista branca). Não substitui o backup duplo.
- Console J12: grave a partida inteira **antes** de digitar qualquer coisa. Os erros e as linhas de identificação ("Hardware: SU..", "Switches: KBD..", "Smart card scanner type:", placa IM) só aparecem na partida. Esperado: SUCF, KBD 1Bh, 1840, IMDB (relatórios 56, 57, 59).

## Bloco 1: observar (15 min)

1. Filme o painel em câmera lenta desde o ligar por 5 minutos. Anote qual LED pisca (**Ready ou Wait**) e quantas vezes.
2. Fotografe os DIPs, o SW7, a serigrafia de J13-J16, o canto do pino 1 da CPU e o J18 (frente e verso). Não mexa em chave: mudar o valor do Scanner ID apaga stitching e calibração.

## Bloco 2: medidas passivas, desligado (20 min)

1. J18 com lupa: terminal escurecido, plástico deformado, solda craquelada. Continuidade dos pinos de GND contra o pad GND5 para confirmar a orientação.
2. Resistência de cada trilho para GND (+5, +3, 5V_CAM, 12V_CAM): procure curto.
3. O elemento entre 5V_CAM e +5: modo diodo nos dois sentidos e ohm baixo. Resistor ou ferrite lê nos dois sentidos; diodo só num.

## Bloco 3: osciloscópio na partida (60 min, Mac desconectado)

Pontas 10x, DC, mola de terra curta no GND5. CH1 = 5V_CAM (disparo single, subida ~2 V, pré-disparo 10-20 %), CH2 = +5, CH3 = +3, CH4 = 12V_CAM, 5 V/div, 20 ms/div. Capture **10 partidas boas e 10 ruins**, salve cada tela como B01..B10 e R01..R10.

Registre por partida: subida 10-90 % do 5V_CAM, atraso de +3 e +5 em relação ao 5V_CAM, ripple (mVpp), afundamento mínimo e em qual trilho, monotônica ou não, partiu ou não.

Critérios heurísticos (ajuste depois de ver as boas): partida ruim tem degrau, platô ou recuo maior que ~100 mV na subida; queda pós-nominal maior que ~3 % (~150 mV no +5); ordem de trilhos diferente; subida bem mais lenta. Compare ruim com bom: diferença clara importa mais que valor absoluto.

Opcional: RESET da CPU (o RESET do 386EX é ativo **alto**). **RESET = 110, CLK2 = 115** (relatório 82, datasheet Intel 272420-007, fig. 2 e tab. 1: as duas batem; o deslocamento vinha de um erro na conversão do PDF para texto). Confira por continuidade, placa desligada: no lado 100–132, só 100, 116 e 130 vão à terra e só 109, 121 e 127 ao trilho de alimentação; CLK2 vai ao oscilador de 50 MHz. Leitura: alto válido a partir de 4,2 V, baixo até 0,8 V. Valor entre 0,8 e 4,2 V com a placa ligada já é suspeito. O canto do pino 1 do IC2 foi inferido, não visto. Não encoste a ponta nos pinos de passo 0,635 mm; meça num capacitor, resistor ou via da trilha.

Opcional: carga mínima da fonte, com a fonte **fora** do scanner: 2,5 Ω 25 W no 5 V e 56 Ω 10 W no 12 V, poucos minutos por vez.

## Bloco 4: câmeras e limpeza (30 min)

1. Anote qual cabo vai em qual conector; fotografe as duas pontas; marque a veia 1.
2. Limpe as duas faces do vidro e o fundo branco com detergente neutro em pano sem fiapos. **Nunca solvente** (dissolve a tinta da máscara do vidro). Olhe a lâmpada.
3. Não abra nem limpe a câmera ou o CCD. Não mexa em parafusos de câmera.
4. Troque os cabos J13 ↔ J14 (desligado): veja se o 30-141 vira 30-140. Só teste; depois volte.
5. Continuidade do cabo IDC de 40 vias, flexionando perto dos conectores.
6. Não troque câmeras de slot.

## Bloco 5: FireWire no macOS (30 min, osciloscópio desconectado)

Boot no macOS (não Boot Camp). Scanner desligado. Conecte o cabo ao Mac, depois ao scanner, depois ligue o scanner e espere o painel estabilizar.

```
system_profiler SPFireWireDataType > ~/fw_profiler.txt
ioreg -r -c IOFireWireDevice -l -w0 > ~/fw_device.txt
ioreg -r -c IOFireWireUnit -l -w0 > ~/fw_unit.txt
ioreg -l -w0 | grep -i -E "SBP2|SBP-2|Login|LUN|Target" > ~/fw_sbp2.txt
ioreg -l -w0 | grep -i -E "0x?8c3|2243|609e|24734|10483|66691|104d8|68824" > ~/fw_valores.txt
```

Repita o profiler depois de desligar e ligar o scanner com o cabo conectado. Esperado: vendor `0x0008C3`, Unit_Spec `0x609E`, SW_Version `0x010483`, Cmd_Set `0x0104D8`, S100.

| Resultado | Significa |
|---|---|
| Nada aparece | Sem nó remoto: cabo, PHY, placa IM ou scanner |
| Aparece com os valores certos | PHY, link e ROM bons; o Código 10 está acima disso |
| Some e volta a cada ~20 s (rode o `ioreg` 3 vezes, com 10 s entre elas) | O scanner provoca bus reset sozinho por falta de comando: laço de reset do firmware confirmado |
| Valores errados ou ROM instável | Defeito de ROM ou firmware |

**Correção (relatório 34, 6/dez):** o macOS só faz o login SBP-2 quando um driver pede, e para scanner não há driver. Por isso a falta de LUN no `ioreg` não quer dizer nada. Só o Linux diz se o login funciona.

## Bloco 6: Linux live (só se o Mac enumerar ou ficar ambíguo)

O Mac do teste é o **iMac branco** (confirmado em 6/dez). Os iMacs brancos Intel têm EFI de 32 bits: use imagem i386 (Ubuntu 16.04 i386) em DVD ou pendrive, ou boot legado pelo Boot Camp (segure Option ao ligar). O live não traz `sg3-utils`: rode `sudo apt install sg3-utils lsscsi` com internet antes de ligar o scanner, ou leve os .deb num pendrive. Confirme antes a porta FireWire de 6 pinos.

```
sudo modprobe firewire-ohci; sudo modprobe firewire-sbp2
sudo dmesg -C            # ligue o scanner e espere 20 s
sudo dmesg > fw_dmesg.txt
ls /sys/bus/firewire/devices/
sudo xxd /sys/bus/firewire/devices/fw1/config_rom | head -20
lsscsi -g
sudo sg_inq /dev/sgN; sudo sg_turs /dev/sgN; sudo sg_requests /dev/sgN   # só leitura
```
`sg_requests` com **sense key 4** (erro de hardware), mesmo com login e `sg_inq` bons, confirma a H4: o scanner está travado em erro e o Código 10 vem dele, não do PC (relatório 03 §4.6). Rode junto com o console J12 gravando.
Login OK com `/dev/sgN` = scanner bom, problema é o Windows. Enumera mas o login falha = estado do scanner ou SBP-2. Não enumera = hardware. **Nada de WRITE BUFFER nem SEND DIAGNOSTIC.**

## Como decidir

| Se você vê | Conclusão | Próximo passo |
|---|---|---|
| Partidas ruins com rampa lenta, afundamento ou ordem diferente | Fonte ou contato | Medir queda em mV no J18; refazer solda dos pinos; carga mínima; ESR dos capacitores |
| RESET cai antes de +5 chegar a 4,5 V | Reset sem power-good | Achar o gerador do reset |
| Partida boa e ruim idênticas | Contato intermitente ou coincidência | Repetir mexendo no plugue e com a ATX |
| Wait 2x | Perfil de luz (30-141) | Limpeza, lâmpada, depois Scanner Maintenance |
| Ready 2x | Placa de câmera ou FPGA CB | Troca de cabos, 5V_CAM e 12V_CAM |
| Mac enumera e Linux faz login | Scanner bom | Foco no Windows e drivers |
| Mac não enumera | Hardware: cabo, PHY, IM, J21 | Medir TPBIAS; comparar com a segunda IMDB |

## Trazer de volta

Telas do osciloscópio e a tabela, vídeo do painel (ou LED e contagem), os quatro `fw_*.txt`, o `dmesg` do Linux, e fotos macro de J13-J16, canto do pino 1 da CPU, J18 (dois lados) e o eletrolítico junto de J22 da fonte.
