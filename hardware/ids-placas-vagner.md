# Identificação das placas do Vagner (HP Designjet 815mfp / Contex GB67M) — lida no console J12

**Atenção:** placa principal SUCF01 e placa FireWire IMDB emprestadas pelo Vagner, montadas no nosso chassi. PMB, calibração e estatísticas abaixo são da placa principal dele. As nossas placas ainda não foram lidas; quando forem, entram numa segunda coluna ou num arquivo ao lado.

Fonte: primeiro boot capturado em 7/dez/2026 ([`logs/console/2026-12-07-boot1.txt`](../logs/console/2026-12-07-boot1.txt)). Número de série e códigos entre parênteses omitidos de propósito.

## Placas e chips
| Item | Valor |
|---|---|
| Placa principal | SUCF01 ("mml default to a SUC board") |
| Placa de interface | IMDB, com IEEE1394 |
| Chip FireWire | TI TSB43AA82, revisão 3h |
| Tipo do scanner (smart card) | 1840 |
| Flash | AMD AM29LV160DB |
| Placas de câmera (CB) | A e B esperadas; ausentes neste boot (câmeras desconectadas de propósito) |
| Rede FireWire | bus ID 3FFh, 2 nós, error code 0h |

## Chaves
| Chave | Valor |
|---|---|
| KBD (painel SKD) | 1Bh (igual ao PMB) |
| SCSI | DBh (PMB: DBh, D2h) |
| VAR | 06h |
| REV | 01h |

## Firmware
| Bloco | Versão | Data |
|---|---|---|
| Boot code | 0041 | 20/set/2002 09:49:32 |
| Firmware | 0077 | "programmed" 01/jan/1999 (relógio não ajustado) |
| Executable | 1335 | 05/nov/2007 15:46:47 |
| FPGA code | 0026 | 05/jul/2004 13:57:20 |
| CRC32 020000..0FFFFF,160000..1CFFFB | 13EA6524, OK | |

## Modelo
- "Contex hp 815mfp (Generic name hp 815mfp) (LFS - CBIA) (USB id 37)". 37 = 0x25, o Model ID do FireWire.
- "Changed model due to switch setting"; "Generic scanner support OFF (Vendor select Primary)".

## Parâmetros (PMB1; os dois PMBs válidos)
- CRC32 356BE603h, write counter 156, restore counter 0, formato 2, 1592 bytes.
- Error flags: None. Autoload on (1000 ms). Todos os trace levels 0.
- Calibração: time stamp −1; perfis mono e cor inválidos; bloco PFB 500000h inválido; valores padrão em uso.
- Máscara de pixels perdidos: 676 e 966 (câmera A), 966 e 676 (câmera B).
- HW test on cold boot: ON. Powerdown timer desativado.

## Estatísticas (SafeRam, 352 de 1024 bytes)
| Contador | Valor |
|---|---|
| Digitalizações | 4946 (15 estendidas) |
| Polegadas digitalizadas / passadas | 72965 / 180032 |
| Cargas de documento | 2637 |
| Boots | 536 (28 frios, 27 quentes) |
| Calibrações | 10 |
| Gravações do PMB na flash | 141 |
| Erros | 1.204.333 |
| Tempo ligado | 125.805.974 s (≈ 34.900 h) |
| Tempo de lâmpada | 50.928.059 s (≈ 14.150 h) |
| Tempo de motor | 117.930 s |
| Motor de câmera | A = 66 s, B = C = D = 0 |
| Selftest status | 0 |
| Born On Date | 132677 |
