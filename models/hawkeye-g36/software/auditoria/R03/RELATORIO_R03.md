# CAMP | Hawk-Eye G36 HC68A — engenharia reversa R03
22/12/2026 — continuação do R02; nenhum programa do scanner foi alterado.

## Resultado executivo
O caminho de referência óptica investigado no Teste 9 de ambas as versões do SCANtest formata uma identificação numérica como 0x%X e consulta OpticalAdjust_Ref. A chave hexadecimal 0x47 é nomeada HAWKEYE G36 no INI de ambos os instaladores e o firmware 79 contém uma entrada D00-0x47 associada a SUFB. O número lido da unidade da CAMP ainda não foi observado: código de identificação de software não se deve confundir com posição de DIP, identificação USB/FireWire ou número de série.

O alias textual HC68A continua incorreto para uma única câmera de 36 pol., mas a seleção numérica 0x47 está coerente com o equipamento. A correção altera a interpretação do R02: a divergência textual não prova que o Teste 9 usará duas câmeras. A referência de uma câmera de 36 pol. segue faltando. Não se aprova comparação óptica com referência OEM, nem se força um perfil de outra máquina. O funcionamento das demais operações do Teste 9 e do assistente requer ensaio real.

## 1 — Execução de instruções originais da DLL, isolada
Ferramenta: Unicorn x86 32 bits, PE mapeado no endereço preferencial, execução da função 0x1000b8b0 de Cam_Ajst.dll nos dois builds. Três chamadas externas foram substituídas por implementações locais: GetModuleFileNameA, GetPrivateProfileStringA e strcpy_s. Não é execução em Windows. A seleção de alias, comparação, loop e retorno são instruções originais. Configuração INI original; 80 casos (2 builds × 10 identificações × 4 chaves); 80 concluídos.

| Identificação | OpticalAdjust_Ref | MTF_Limit | MTF_MaxDiff_Limit | Stitch.dll |
|---|---|---:|---:|---|
| 0x47 (G36) | G6C1W36_OpticalAdjustpattern.CON | 20 | 17 | não |
| 0x36 (Mx), 0x2E (Cx) | G6C1W36_OpticalAdjustpattern.CON | 20 | 17 | não |
| HAWK-EYE G36 / G36+ / Nova 36e / Nova 36e+ | G6C1W36_OpticalAdjustpattern.CON | 20 | 17 | não |
| HC68A / HC68A+ | G6_H_C2W42_OpticalAdjustpattern.CON | 25 | 17 | sim |
| UNKNOWN_MODEL | Not Found | — | — | — |

Não interpretar os limites internos como tolerâncias físicas certificadas. As 11 DLLs explicitamente listadas pelo alias 0x47 estão presentes em TargetDir nas duas versões. A leitura dos limites não comprova que o algoritmo os aplica em todos os modos; não confundir a saída da rotina com aprovação da óptica.

## 2 — Referência ausente: caminho de erro comprovado por emulação
A segunda execução isolada começa logo após a consulta ao INI do carregador de referência. Foram exercitados quatro casos (duas versões × duas referências ausentes). sprintf, fopen e tratamento gráfico de mensagem simulados; fopen retorna NULL para os arquivos ausentes. O código original monta o caminho para a referência na pasta do programa, abre em modo rb, gera mensagem de arquivo inexistente e retorna AL=0. Não afirma que todo o Teste 9 pare; a rotina específica de carregamento falha. Nenhum CON falso foi criado.

Endereços virtuais preferenciais em 7.9.6: 0x10015920 início da função de referência, 0x10015980 formato 0x%X, 0x100159a7 chamada ao resolvedor, 0x10015a19 chamada a fopen, 0x10015a3b referência à mensagem de erro; 0x10015dd4 zera AL. No build 7.9.3, os pontos correspondentes estão 0x10 bytes antes. O resolvedor 0x1000b8b0 coincide nas duas versões.

## 3 — Dependências reais encontradas dentro de CABs
SCANtest 7.9.3 e 7.9.6 e WIDEsystem 3.6.3: programas PE32 x86, cabeçalho de subsistema 5.0. Manifestos declaram Microsoft.VC90.CRT e Microsoft.VC90.MFC versão 9.0.21022.8/x86. Os três incluem redistribuível vcredist_x86.exe. Não foi validada a instalação Side-by-Side nem a assinatura. Os redistribuíveis usam CAB LZX e não foram extraídos com cabarchive.

Scanner Maintenance 2.1: SM.exe PE x86, subsistema 4.0, importa MFC71.DLL, MSVCR71.DLL e MSVCP71.DLL. Foi encontrado um CAB adicional embutido no MSI Scanner Maintenance.msi (offset 173568, tamanho 1523095), com 15 DLLs PE, incluindo MFC71 7.10.3077.0, MSVCR71 7.10.3052.4 e MSVCP71 7.10.3077.0. Portanto as dependências VC7.1 existem no pacote, não recomendação de baixar DLLs avulsas ou alterar System32. Não executar firmware como solução de dependências.

## 4 — Scanner Maintenance: 58 referências de cor IT8
A extração de IT8_files resultou em 58 arquivos, cada um declarando 288 amostras. Total 16.704 amostras, todas passaram na contagem de registros e campos e cada tabela apresenta IDs únicos. Fabricantes declarados Agfa e Wolf Faust. Verificação auxiliar da consistência XYZ -> Lab com branco D50 produziu máximo por arquivo entre 0,1726 e 0,5522 Delta E76, devido entre outros fatores às diferenças de branco de referência/arredondamento; NÃO é medida de desempenho do scanner. A tabela deve corresponder à identificação/lote da folha física e pode ser necessária referência individual apropriada; o R02 foi impreciso se interpretado como nenhuma referência IT8 existente no instalador. Não imprimir os valores Lab como target físico certificado.

## 5 — Próximo ensaio de bancada
O BAT COLETAR_HAWK_XP.bat apenas consulta chaves USB do dispositivo HC68A/+, procura chaves FireWire HC68A e arquivos Contex/manifestos; escreve HAWK_G36_DIAGNOSTICO.txt no mesmo diretório. Não instala, executa software Contex ou altera scanner/registro/rede. A coleta deve ser feita no XP real, com o scanner conectado. Não foi executada neste ambiente Linux; validar no XP. O log pode conter o serial do scanner: revisar antes de enviar. Se o software foi instalado fora de Program Files\Contex, a busca de arquivos não alcança a pasta personalizada.

Solicitar telas do WIDEsystem (Info), SCANtest Teste 1, Teste 9 (quantidade de câmeras, Detail View, mensagens) e foto da etiqueta e da folha original. O SCANtest pode ativar modo de teste ao abrir; não alterar dados, ajustes ou botões de gravação. Teste 9 somente para ver leitura/estado e sair conforme documentação. Não realizar Teste 11 de stitching para máquina confirmada de uma câmera; não carregar CON de outro modelo. Não executar assistente de ajuste nem calibração SM com os protótipos. Sem original, manter apenas ensaio de leitura e impressão R01.

## 6 — Entregáveis e reprodução
- emulation.json e missing_ref.json: resultados das rotinas x86 isoladas.
- emulate.py e missing_ref.py: reprodução em instalação moderna de Python com pefile e unicorn (não no XP).
- runtime_audit.py/json: inventário dos binários e CAB aninhado, requer pefile e cabarchive.
- it8_audit.py e it8_inventory.csv: auditoria das referências instaladas, Python padrão.
- COLETAR_HAWK_XP.bat: coleta passiva no XP.
- Os scripts recebem a pasta dos instaladores já extraídos, conforme R02; não contêm executáveis OEM nem fazem alterações nos programas.

Fontes:
- https://contex.com/support/hawkeye/
- https://www.cadservices.co.uk/moreinfo/contex-hawk-eye-g36-flyer.pdf
- https://www.scribd.com/document/272729363/FSHTSG1-1-0-contex-scanner-sm
- https://suporte.akad.com.br/suporte/procedimentos/contex/Como-calibrar-e-alinhar-HAWK-EYE-G36-CHAMELEON-G600-COUGAR-G600.pdf
Evidência primária: binários originais extraídos no R02, INI originais, tabela sixth.tbl, referências IT8 e resultados reproduzíveis desta auditoria. O relatório R03 complementa o R02, não substitui o kit de instalação. Nenhum teste de bancada real foi executado.
