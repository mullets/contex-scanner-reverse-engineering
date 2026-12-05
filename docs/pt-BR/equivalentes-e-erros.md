# Scanners equivalentes e o que se sabe sobre os dois erros (05/12/2026)

English version: [equivalents-and-errors.md](../en/equivalents-and-errors.md)

Resumo do que já estava nos relatórios [research/psu/04](../../research/psu/04-contex-scanner-psu-reports.md) e [research/psu/10](../../research/psu/10-firewire-and-supply-noise.md), mais a rodada de 05/12 com os nomes de outras marcas.

## Mesmo scanner, outros nomes

| Nome | Código Contex | Fonte |
|---|---|---|
| HP Designjet 815mfp / Scanner 4200 / cc800ps | etiqueta GB67M | etiqueta da unidade; artigos HP compartilhados |
| Contex Cougar 36 | GB67D | lista de serviço da Contex |
| **Vidar Atlas 36** | GB67D | lista de serviço da Contex ("COUGAR 36 / Atlas 36") |
| Contex Chameleon 36 / Vidar Select 36 | GD67D | lista de serviço da Contex |
| Contex Cougar Tx 36 / Vidar Atlas P36 | GK67D | lista de serviço da Contex |
| Contex Chameleon Tx 36 / Vidar Select P36 | GL67D | lista de serviço da Contex |
| Contex Cougar G600 / Vidar Atlas 600e | GU67D | página de suporte G600 (descontinuado, sem suporte) |

- FATO: a área de serviço da Contex (guias de serviço, boletins) é protegida por senha. Dá para pedir acesso pela página "Restricted support" ou por um distribuidor.
- FATO: buscas por "Vidar Atlas" não trouxeram nenhum relato de defeito de fonte ou de FireWire.

## Erro 1: a fonte não parte direito

| O que se sabe | Tipo |
|---|---|
| A fonte é a Mean Well PPQ-1003D (peça HP Q1278-60072), listada no adendo do manual Contex | FATO |
| Um técnico do Copytechnet diz que a fonte desses scanners é ruim e manda trocar primeiro quando a partida é difícil | RELATO |
| Um caso de 2023 (815mfp) só ligava depois de replugar a alimentação da placa principal, igual ao nosso, sem desfecho publicado | RELATO |
| No tópico do Copytechnet sobre esta unidade: 5,3 V estava em 5,5 V (ajustado) e **3,3 V em 2,9 V**, fora da faixa do manual (±0,1 V) | RELATO (medida do dono) |
| Uma oficina espanhola cita partida aleatória ou dependente de temperatura como defeito típico da PPQ-1003-R4 no HP 815mfp | RELATO |
| Causas candidatas: circuito de partida no limite, carga mínima no 5 V, travamento da proteção de sobretensão | DEDUÇÃO (relatórios 11 a 14) |

## Erro 2: FireWire com Código 10 (aparece o nome, com ponto de exclamação amarelo)

| O que se sabe | Tipo |
|---|---|
| O guia do usuário Contex (mesma família WIDEsystem) diz: se o scanner foi conectado antes de instalar o WIDEsystem, ele aparece no Gerenciador de Dispositivos com ícone amarelo de erro. Solução: remover a entrada, desligar tudo, instalar o WIDEsystem e só então conectar | FATO (manual Contex) |
| No PC original estão instalados o software HP 3.0.1 **e** o WIDEsystem da Contex. Dois pacotes de driver para o mesmo aparelho podem disputar o dispositivo | DEDUÇÃO, a testar |
| O chip FireWire da placa IMDB (TSB43AA82A) roda em 3,3 V. Com o 3,3 V em 2,9 V, ele pode responder a pacotes curtos (o nome aparece) e falhar no resto | DEDUÇÃO, coerente com o sintoma |
| No Windows 7 a pilha FireWire foi reescrita e quebrou aparelhos antigos; a Kodak manda trocar para o driver "legado" | FATO (Kodak), vale para testes em Windows 7 ou mais novo |
| Um 815mfp sadio só funcionava no PC original com Windows 2000 | RELATO |
| A HP indica, para "scanner não encontrado", trocar o cabo FireWire ou a placa de interface | FATO (HP) |

## O que fazer, em ordem

1. Corrigir o 3,3 V (solução barata ou ajuste) e confirmar 3,25 a 3,35 V no J18 e na placa IMDB.
2. No PC original: remover o scanner do Gerenciador de Dispositivos, desinstalar um dos dois pacotes (HP 3.0.1 ou WIDEsystem), reiniciar, instalar só um e conectar o scanner por último.
3. Se continuar com Código 10: capturar no Linux (`dmesg` com `firewire_ohci debug=3`) para ver onde para.
4. Pedir acesso à área de serviço da Contex.
