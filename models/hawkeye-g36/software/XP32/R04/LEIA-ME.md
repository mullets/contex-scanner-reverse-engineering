# CAMP — Hawk-Eye G36 HC68A | Windows XP 32 bits — R04
22/12/2026

## Configuração de bancada
Windows XP SP3 x86, preferencialmente em disco/imagem dedicada, sem acesso à internet. Não substituir o ambiente do HP 815mfp que já opera sem antes ter backup. Instalar, como administrador, WIDEsystem 3.6.3 build 26795, reiniciar, conectar o G36 via USB ou FireWire (um de cada vez) e verificar reconhecimento. Depois Scanner Maintenance 2.1 build 3185. Usar SCANtest 7.9.3 build 33937 como primeira tentativa e 7.9.6 build 44461 como alternativa em instalação separada ou após remoção da anterior. Não há confirmação de superioridade de 7.9.3: ambos têm o mesmo comportamento nas rotinas testadas. Não atualizar firmware, não modificar DLLs, INI ou CON. O ZIP R04 exclui o atualizador de firmware propositalmente.

Fonte oficial: https://contex.com/support/hawkeye/ — HC68A, WIDEsystem, Scanner Maintenance, XP 32 bits e firmware 79. SCANtest é utilitário de serviço investigado a partir dos instaladores originais previamente reunidos, não aparece nessa página.

## Resultado de compatibilidade do pacote
- 18/18 binários críticos selecionados têm arquitetura x86 PE32 e versão de subsistema compatível com XP 5.1. Isso não é um teste de instalação ou de todas as APIs importadas.
- INF XP original com quatro entradas exatas: USB VID_0CEF/PID_0027 (HC68A), PID_0028 (HC68A+), SBP2 Contex__&HC68A___________&CmdSetId104d8 e SBP2 Contex__&HC68A+__________&CmdSetId104d8. USB PID e ID numérico do SCANtest são distintos.
- WIDEsystem inclui CtxWia.dll e drivers XP. Os dois SCANtest e WIDEsystem incluem redistribuível VC90 x86; SM inclui VC71 no CAB do MSI. Permitir que instaladores originais façam a instalação de dependências. Não baixar DLL avulsa.
- Nenhuma montagem executada em XP real; não foi possível emular o SO completo nem um barramento scanner real.

## Ensaios R04 — instruções originais executadas em Unicorn x86
| Grupo | Casos | Resultado |
|---|---:|---|
| SCANtest resolver original; 2 builds x 476 seções/IDs x 6 chaves | 5712 | 5712 coincidiram com oráculo independente |
| SCANtest leitores CON originais; 2 builds x 15 referências x 10 leituras | 300 | 300 coincidiram |
| SCANtest mutações sintéticas CON | 694 | 672 coincidiram, 2 divergências, 20 pararam |
| SCANtest alias/buffer sintético | 28 | 8 não completaram (6 ciclos, 2 buffers mínimos); 20 completaram |
| WIDEsystem e SM ctx_ldr.dll — quatro cópias, 16 getters cada, cinco cenários | 320 | 320 coincidiram |
| SM Delta_E.dll — limites e ramo negativo de aprovação | 1540 | 1540 coincidiram |
| **Total de execuções R04** | **8594** | Testes heterogêneos, não significam 8594 digitalizações. |

Limitações: chamadas Windows do resolver e do leitor CON substituídas por stubs, sem XP real. Em ctx_ldr.dll o flag de inicialização foi injetado e o callback simulado; oito getters complexos (duas funções x quatro cópias) excluídos. Nenhuma chamada de comunicação real. No caso sem callback, scanGetNextScanner retorna -117; Info e Id retornam zero. HardwareType retorna 2 como fallback: não é prova de detecção. Em SM, os quatro getters foram testados com todos os 256 valores de flag, e com ponteiro nulo; o ramo negativo IsScannerApproved cobriu todos os 255 status diferentes de 9 e ponteiro nulo, com dois flags. Status 9 não foi exercitado, pois implica outros algoritmos; não se declarou aprovação. Os valores Delta_E extraídos não são tolerâncias certificadas do G36. Nenhum firmware foi executado.

## Folha de regulagem: bloqueio específico
A seleção numérica 0x47 identifica HAWKEYE G36 no INI original dos dois SCANtest e resolve G6C1W36_OpticalAdjustpattern.CON, perfil de uma câmera de 36 polegadas, MTF_Limit=20, MTF_MaxDiff_Limit=17; sem Stitch.dll. A designação textual HC68A em ambos os INI resolve outro perfil (duas câmeras de 42 polegadas), não deve ser forçada. A referência G6C1W36_OpticalAdjustpattern.CON não está nos instaladores. Ausência já levou à falha reproduzível do carregador de referência no R03. Os 15 CON encontrados em cada pacote têm formato analisável mas não são substitutos. A emulação das mutações revelou que entradas inválidas podem ser aceitas e que campos sem terminador podem levar a leitura fora da faixa simulada. Não produzir um CON artificial nem renomear os de outro scanner.

O kit gráfico R01 é experimental. Pode ser usado para medir qualidade da impressão, foco e geometria, sem acionar ajuste ou gravação no scanner. Não equivale à folha original nem a um target IT8 certificado. As 58 referências IT8 originais do Scanner Maintenance identificadas no R03 precisam corresponder à folha física, fabricante e lote. Próximo passo: recuperar folha OEM e CON correto ou capturar dados reais e validar um substituto, primeiro em leitura passiva.

## Procedimento XP
1. Descompactar o ZIP por inteiro em uma pasta local. Confirmar XP SP3 de 32 bits. Preservar imagem do disco; desconectar scanner.
2. Executar INSTALAR_XP32.bat do kit. Escolher 1, reiniciar se solicitado. Depois conectar somente um cabo (USB ou FireWire).
3. Abrir WIDEsystem, confirmar nome/serial/identidade e que não aparece erro de dispositivo. Não confundir devnode histórico com detecção atual.
4. Rodar DIAGNOSTICO_XP.bat (somente leitura, gera TXT na pasta). Enviar log revisado e tela Info. WMIC é opcional.
5. Instalar SM e um SCANtest. Verificar telas sem iniciar calibração. Observar Teste 1 e mensagem do Teste 9 sem alterar parâmetros; sair conforme documentação. Se não houver referência correta, parar antes dos ajustes. Não rodar stitching para unidade monocâmera confirmada.
6. Só após identificação e estabilidade do scanner, ensaiar leitura de documento descartável, sem originais de acervo.
7. Não rodar Python ou Unicorn no XP. As fontes em auditoria/ foram utilizadas em ambiente moderno, apenas para reproduzir ensaios. O BAT não altera rede, registro ou firmware; o INSTALAR_XP32 inicia instaladores escolhidos pelo operador e estes modificam o sistema.

## Conteúdo
Instaladores OEM (quatro EXEs, hashes SHA256 conferidos contra R01), menu BAT, diagnóstico BAT, relatório, CSV/JSON com resultados e scripts de reprodução (Python moderno com pefile/unicorn). Auditoria R03 disponível separadamente. O BAT foi inspecionado estaticamente e não executado em XP neste ambiente.
