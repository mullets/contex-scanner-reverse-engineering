# Projetos parecidos no hackaday.io e no hackaday.com (5/dez/2026)

Busca por: Contex, scanner de grande formato, FireWire SBP-2, fonte Mean Well substituta, console serial em 386EX. Rótulos: FATO (lido na página), DEDUÇÃO.

## Resultado

- **Nenhum projeto sobre scanners Contex ou HP Designjet** apareceu no hackaday.io. Este repositório parece ser o primeiro. (FATO: buscas sem resultado)

## O que serve de ideia

| Projeto | O que é | Por que interessa |
|---|---|---|
| [FireWire no Raspberry Pi](https://jeffgeerling.com/blog/2026/firewire-on-a-raspberry-pi) e [HAT FireWire](https://jeffgeerling.com/blog/2026/minidv-with-raspberry-pi-firewire-hat) (Jeff Geerling, mar/2026, noticiado no Hackaday) | FireWire no Raspberry Pi 5 com adaptador Mini PCIe ou com um HAT próprio (Firehat, chip VIA VT6315N; outra montagem usa TI XIO2213A) | Um Linux moderno e barato como computador do scanner e para o teste `firewire-sbp2`. O autor diz que deve funcionar nas versões novas do Linux até pelo menos 2029. O macOS 26 Tahoe tirou o FireWire. (FATO) |
| [Mac IIsi com fontes Mean Well](https://tinkerdifferent.com/goto/post?id=47004) (CayMac) | Placa que junta várias fontes Mean Well pequenas (IRM-60-5, IRM-10-12, IRM-02-5) e um relé no lugar da fonte original | Mesmo conceito da nossa solução barata: módulos prontos numa placa de suporte. Modelo para uma placa no Flux/PCBWay. (FATO) |
| [Fonte do Amiga 500 com Mean Well GP50A](https://www.techtravels.org/?p=2554) | Fonte comercial de várias saídas no lugar da original | Precisou de resistores de carga mínima no +12 V e no −12 V, igual à carga mínima da PPQ. (FATO) |
| [Roland MKS-80](https://blog.jacobvosmaer.nl/0045-mks-80-psu/) | Troca de fonte por uma Mean Well RT-50C | Relato de dano ao instrumento durante a troca: cuidado com pinagem e sequência. (FATO) |
| [Project Gigapixel](https://hackaday.io/project/202945-project-gigapixel-linear-ccd-camera) | Engenharia reversa do CCD linear e do gerador de tempo de um scanner Epson | Método (osciloscópio + datasheet + farejar dados de uma unidade boa) útil se um dia for preciso estudar as placas de câmera. (FATO) |
| [Scanner por iSCSI](https://hackaday.com/2024/05/12/answering-all-your-iscsi-scanner-questions) (xssfox) | Scanner SCSI antigo exposto na rede | Ideia para o futuro: um Pi com FireWire ligado ao scanner e servindo a rede. (DEDUÇÃO) |
| [Placa 80188, log de firmware](https://hackaday.io/project/28954/log/159797) | Console serial de placa embarcada antiga | Lição: o conector serial da placa tinha pinagem diferente da do PC; só funcionou com adaptador. Vale para o J12. (FATO) |

## Próximos passos possíveis

1. Publicar este projeto no hackaday.io com link para o GitHub (pode atrair donos de Contex/Vidar/HP).
2. Considerar um Raspberry Pi 5 com FireWire (chip TI) como computador do scanner, se o Windows continuar dando Código 10.

---

**English summary.** No Contex or HP Designjet scanner project exists on hackaday.io. Useful ideas: FireWire on Raspberry Pi 5 (Jeff Geerling, 2026; supported in Linux until at least 2029) as a modern host and for `firewire-sbp2` tests; multi-Mean-Well carrier boards (Mac IIsi CayMac kit, Amiga 500 GP50A with minimum-load resistors) matching our low-cost PSU idea; Project Gigapixel's CCD reverse-engineering method; a serial-console pinout lesson for J12.
