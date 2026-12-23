# CAMP — Teste 9, MTF e hipóteses de duas câmeras, R08
23/12/2026 — exclusivamente laboratório; NÃO instalar nem gravar ajustes.

## Decisão
G02 R07 não aprovada para produção definitiva. O CON experimental ideal passa pelo carregador e pela classificação MTF nativa, mas não é robusto a ruído e fase de rasterização. Não foi executada a interface integral do Teste 9 em Windows com dispositivo físico. O ajuste óptico é manual no procedimento Contex; o laboratório testa cálculo MTF e centros de linha, não a movimentação dos componentes, a manutenção final ou o alinhamento físico.

## Identidade do equipamento
SCANtst6.ini (instaladores 7.9.3/33937 e 7.9.6/44461): HAWK-EYE G36 e ID 0x47 apontam para HAWKEYE Cx 36+, G6C1W36_OpticalAdjustpattern.CON, MTF 20, MaxDiff 17, sem Stitch.dll. HC68A e HC68A+ apontam para HAWKEYE C2, G6_H_C2W42_OpticalAdjustpattern.CON, MTF 25, MaxDiff 17, com Stitch.dll. O site oficial vincula G36 a HC68A, e o catálogo comercial especifica CCD único. Contradição não resolvida. O usuário suspeita de duas câmeras físicas. Confirmar por Teste 1, lista de câmeras no Teste 9, CON real SALVO (CameraCount, CameraAPix, CameraBPix) e fotografia das unidades ópticas com aparelho desligado. Não modificar INI, DIP ou parâmetros para forçar identificação.

O original G6C2W36_OpticalAdjustmentPattern.con pertence ao COUGAR Tx 36+, geração 6, largura declarada 36", CameraCount=2, CameraAPix=CameraBPix=22500 bytes, Width=45000 bytes (7500 tripletos/câmera). Não equivale ao Hawk. LAB_G02_C2_3750x2.con divide o perfil anterior ao meio sem modelar sobreposição; LAB_G02_C2_7500x2.con interpola o perfil para 15000 pontos e divide ao meio (não acrescenta resolução física). Ambos têm cabeçalhos LAB distintos e os offsets foram verificados nas duas builds e em dois nomes de referência simulados, 8/8 com RGB exato e fronteiras de 3750/7500 ou 7500/15000. Isso não significa que foram selecionados automaticamente pelo INI de um G36, nem que as câmeras tenham essas dimensões.

## MTF — execução de código original
Cam_Ajst.dll 7.9.6: 0x10019010 (wrapper RGB), 0x10018a80 (modulação por canal), 0x10018d90 (consistência RGB), 0x100185e0 (decisão), 0x10018540/0x100217d0 (busca de janela no perfil de referência). 7.9.3: wrapper 0x10019000, modulação 0x10018a70, consistência 0x10018d80, decisão 0x100185d0. Rodamos x86 em Unicorn, alocando previamente objetos e buffers; substituímos somente memset importado por equivalente em Python. O resto do cálculo, incluindo x87, busca de janela e decisão, é nativo. O perfil de referência fornecido é G02 sintético; os buffers simulam leitura, não comandos físicos. Metadados RGB, sample count, margens e fatores de normalização 1 foram injetados; branco/preto hipotéticos 255/0 e 180/10. A janela automática exclui 10 amostras nas bordas neste sinal; também ensaiamos ROIs C1–C3 explicitamente injetadas para diagnóstico. Nenhuma dessas hipóteses é uma medição de ganho do aparelho.

O algoritmo de modulação busca extremos estritos comparados com vizinhos ±1 e ±2, coleta 30 máximos e 30 mínimos, ordena, usa o elemento de índice 15 e calcula a diferença, normalizada pela escala branco/preto e fator do canal. Propaga o último valor até a extremidade da janela. Uma janela inteira pode parecer positiva mesmo onde não há padrão físico. A decisão RGB usa menor valor positivo (256 representa ausência de medida), maior desvio em relação à média inteira RGB (−1 se não houver dados RGB simultâneos); exige menor valor >= limite e desvio >=0 e estritamente <17. AL=1 do wrapper não é aprovação. Esta métrica interna não é MTF metrológica MTF50.

144 execuções monocâmera (9 sinais × 4 janelas × 2 normalizações × 2 builds), resultados exatamente iguais entre builds, 72 classificações positivas e 72 negativas. Não é taxa de confiabilidade de produção. Tabela com branco/preto 255/0, janela automática de 10 a 7490:
| Sinal | Menor RGB | Desvio máximo | Classificação |
|---|---:|---:|---|
| G02 exato | 60 | 4 | passa |
| Gaussiana sigma 0,5 px | 54 | 4 | passa |
| Gaussiana sigma 1 px | 32 | 6 | passa |
| Gaussiana sigma 2 px | 3 | 11 | falha |
| Ruído gaussiano sigma 1 nível digital | 1 | 45 | falha |
| Controle plano | 256 | -1 | falha (ausência de extremos) |
| Senoide RGB | 60 | 0 | passa |
| Senoide desequilíbrio RGB | 18 | 28 | falha |
| OEM25 reamostrado | 1 | 35 | falha |
G02 exato C1 passa 60/4; C2 e C3 são indeterminadas (256/−1) por platôs e falta de extremos estritos. Com sigma 0,5 px, C1=54/4, C2=58/4, C3=60/4. Com ruído 1 DN, as três ROIs passam (60/5, 61/4, 61/4), mas a janela completa falha: áreas brancas e ruído podem gerar falsos extremos, além de a propagação mascarar lacunas. O próximo desenho deve testar padrões periódicos contínuos e diferentes fases/amostragem; não fabricar ainda.

## Duas câmeras
12 execuções nativas, 2 contagens × 3 sinais × 2 builds, MTF 25, desvio <17, branco 255/preto 0. G02 exato: 3750+3750 min 60/60, desvio 4/4; 7500+7500 min 58/58, desvio 5/4. Desfoque sigma 0,5 px: ambas passam. Ruído sigma 1 DN: ambas câmeras falham nos quatro casos (semente inicial fixa, realizações diferentes por build). Nenhuma sobreposição, inversão, offset mecânico, costura ou perfil físico foi assumido como conhecido. Não são validações de Teste 11.

## Alinhamento
Rotina nativa de centro de barras R07 (7.9.6 0x10021320, 7.9.3 0x100213b0), aplicada a perfil da G02 renderizado a 2400 dpi, integração horizontal 16 subamostras e alterações de X/Y/escala/tilt. A contagem é uma regra de laboratório baseada nos retornos positivos da função nativa com limiar 128, não decisão do assistente Windows. Barras sem retorno 1 excluídas. 12 cenários (6 × 2 builds), iguais. O manual para HA/HB/HC especifica 8 barras B em cada ponta e degrau 0,15mm. A tolerância 0,1% em largura é referência provisória baseada na seção HA/HB, e não SWU OEM validada para HC.
| Cenário | B E/D | largura simulada mm | observação |
|---|---|---:|---|
| Nominal | 8/7 | 914,40066 | um centro B não detectado, embora R07 em outra rasterização tenha 8/8 |
| Y +0,15 mm | 9/8 | 914,40066 | detecta deslocamento |
| Y −0,15 mm | 7/6 | 914,40066 | detecta deslocamento |
| inclinação +0,35 mm/m | 7/8 | 914,40066 | assimetria |
| X +0,5 mm | 8/8 | 914,40027 | centro deslocado para 499,50047 |
| escala +0,2% | 8/8 | 916,22672 | desvio ~0,2%, fora do limite de laboratório; ambiguidade de identificação de barra central |
Não foi validado SWU OEM, centro nominal do CCD, ou juntas entre duas câmeras. Os resultados de largura são indicadores de laboratório, não medição física.

## Reproduzir
Python 3, scipy, numpy, PyMuPDF, Unicorn, pefile; usar extrações OEM R06 e arquivos LAB, não instalar em Windows. A partir da pasta source:
- python mtf_lab.py EXTRACTED_ROOT DELIVER DELIVER/LAB_NAO_INSTALAR
- python dual_lab.py EXTRACTED_ROOT DELIVER DELIVER/LAB_NAO_INSTALAR
- python dual_con_loader.py EXTRACTED_ROOT DELIVER
- python alignment_lab.py EXTRACTED_ROOT DELIVER DELIVER/folhas/HAWK-G02_Perfil_AB_C_1000x150_R07.pdf DELIVER/LAB_NAO_INSTALAR/LAB_G02_N7500.con

CSV/JSON/NPZ com as decisões e mapas; apenas código original de teste CAMP, nenhum DLL OEM distribuído. Não renomear LAB para nome OEM. Não gravar calibração experimental.

## Fontes
https://contex.com/support/hawkeye/
https://www.cadservices.co.uk/moreinfo/contex-hawk-eye-g36-flyer.pdf
https://www.wholesalescanners.com/PDFs/Contex/contex_scanners-eng.pdf
https://manualzilla.com/doc/7248806/fsh-tsg-001-prepared-by (sec. 3.2.1–3.2.5)
SCANtst6.ini e CON das extrações R06; auditoria R07.
