# Teste 27 do HP 815mfp • cálculo de SWU e VPU

**Situação da R03 — sem aprovação automática.** O perfil de referência HP apresenta o mesmo bloqueio com o estado original. A única aprovação conjunta na etapa 17 dependeu de uma alteração experimental na memória de trabalho e de projeção ideal. Nenhum resultado autoriza ajuste mecânico ou gravação de calibração.

## Por que aparece −1

Os endereços são virtuais da CamAdjWz.dll, base 10000000 em hexadecimal. Os deslocamentos partem do analisador e somam 0xFA0 por câmera, salvo indicação diferente.

1. A cada análise 10019B1E coloca as câmeras no estado 1. Em 10019A46 e 10019A49 a DLL grava −1,0 nos dois doubles de SWU em +228 e +230. Um SWU de −1 pode indicar ausência de cálculo.
2. 10019DC3 e 1001A055 selecionam origem zero para A. 10019E9F e 1001A105 gravam +34. O início do sinal utilizável em +3C é 676. Os dois valores representam coordenadas distintas.
3. Em 1001A5D6 o programa testa a origem. A escrita subsequente preserva os flags. 1001A5DC salta para 1001A89E se o valor for menor ou igual a zero. O estado de A muda para 6. A função retorna antes de procurar as marcas de B. 1001A863 não é alcançado nessa análise.
4. B conserva os dois limites de padrão em +44 e +48 iguais a −1. A rotina 1001DD00 avalia a largura em mm como ((+44 − +3C) + (+40 − +48)) × 25,4 / ppi. No perfil HP isso equivale a 9037 × 25,4 / 421, cerca de 545,2 mm. A janela observada vai de 85% a 110% de 72,7 + 62,6 mm, ou 115,005 a 148,83 mm, com exclusão dos extremos. 1001DDEB muda B para 7. No controle com A sem sinal e B intacta, B encontrou 12691 e 19476 e passou pelo cálculo.
5. 1001B20B só entra no cálculo principal de SWU com estado 1. 1001CD83 aplica o mesmo requisito ao VPU. No percurso normal A e B chegam com 6 e 7. O SWU continua em −1. 1001DEA2 posteriormente deixa 7 nas duas câmeras. Na etapa 17 a rotina 100137B0 rejeita o primeiro SWU negativo de cada câmera.
6. Deslocar o conteúdo do canal A em uma amostra não muda +34. Não há evidência de que acrescentar uma margem ao PDF resolva a origem nula.

## Cálculos reproduzidos

**SWU.** No caminho medido em 1001B91D–1001B95E, a DLL registra uma posição fracionária de transição em +218 ou +220. O valor esquerdo corresponde a (transição − primeiro ativo) × 25,4 / (ppi × 0,7). O direito usa (último ativo − transição) com o mesmo fator. A 421 ppi uma unidade corresponde a 11,6024 amostras. O verificador recompõe 508 valores com erro máximo inferior a 2 × 10⁻¹³. Há caminhos alternativos em 1001B997 e 1001BA6A. O par auxiliar +258 e +260 pode receber −1605 e não é o VPU apresentado na tela.

**VPU.** No caminho observado em 1001CD30, cada lado usa 16 diferenças de intensidade percorridas em ordem decrescente. O divisor começa no maior entre 1 e metade da leitura em EDX+8A8 no ponto 1001D6C3. A cada passo o divisor incorpora o máximo observado. A DLL soma 100 × diferença / divisor apenas se o resultado superar 5. O acumulador inicial é −1. Há tratamento adicional em 1001D781–1001D81D que pode substituir o valor por 150. A rotina 10004C34–10004D3F aplica fator 0,01, média de duas amostras e subtrai 0,4 quando a média supera 0,4. Exemplo da R03 com desfoque 0,05 mm no ensaio experimental, 799 se converte em 7,59. Sem cálculo, −1 se converte em −0,01. A verificação independente usa as diferenças intermediárias da DLL. Nas 192 acumulações o maior erro absoluto foi 1,14 × 10⁻¹³.

## Decisões na etapa 17

- 100137B0 verifica soma dos SWU entre 5 e 7 e diferença absoluta até 1, além de VPU entre 4 e 12 por lado com diferença absoluta até 3.
- 10013AA0 testa foco mínimo de 0,65 no primeiro campo e condições adicionais no outro lado.
- 10013720 restringe a soma dos SWU ao intervalo de 5,75 a 6,25. 10006260 verifica necessidade de ajuste vertical. A aprovação conjunta passa por 1000CD7A. O ramo 1000CDA9 não indica aprovação.
- Com desfoque 0,050 mm e projeção estimada da referência, somente no ensaio com origem substituída, as somas foram 6,0292 em A e 6,5504 em B. B falhou no critério estreito. Com 0,060 mm o foco estimado de 0,5467 também ficou abaixo de 0,65. Essas grandezas dependem da projeção e não são medições do equipamento.
- Na projeção ideal, desfoque 0,050 mm e origem experimental 1, ambas as câmeras alcançaram 1000CD7A. Foram 16 substituições de origem. Com projeção ideal e origem nativa a DLL manteve −1. O único resultado positivo entre 28 percursos é um controle experimental.

## O que foi executado

A emulação usa respostas de presença por sequência de consultas ao dispositivo, sem ler o número da tela para escolher a resposta. A versão simulada é parametrizada. O campo de identificação 496 reproduz o número da referência hp 800mfp, indicada também para o 815mfp pelo SCANtst6.ini. O perfil não é uma captura nova do 815mfp. Os dumps RGB 1523 e 1527 foram usados como controles. Nenhum firmware foi executado.

A coluna origem_experimental = 0 preserva os campos nativos. Valores positivos indicam intervenção explícita em +34 antes da chamada 10019CCD em cada análise elegível. O código x86 permaneceu protegido e idêntico. A intervenção altera o estado interno do algoritmo, sem equivalência demonstrada no driver. Ela serve apenas para isolar a causa. Não é correção para o scanner. O controle semA zera somente a entrada RGB de A e permite observar B com a origem produzida pela DLL.

O banco despacha as etapas de validação desde 11 até o diagnóstico ou pedido de outra ação. Interface, importações do Windows, exportação, relógio, threads, presença, páginas de configuração e leituras são simulados. A entrada repete uma linha a 60 mm. A projeção con estima o campo pela referência. A ideal fixa o campo óptico em 545,45 mm. O percurso não cobre o menu inicial, motores, passagem física, conclusão integral do teste ou gravação. Para esclarecer a diferença remanescente, comparar no aparelho as gravações de +34, o ramo 1001A5DC e os estados em 1001B20B usando o mesmo binário antes de intervir na folha.

## Reprodução

Usar Python 3, Unicorn 2.1.4, PyMuPDF, NumPy e SciPy. Colocar junto aos scripts CamAdjWz.dll, G6C2W42_OpticalAdjustpattern.CON, SCANdump-1523.con, SCANdump-1527.con e CAMP_HP815_Ajuste_Optico_R03.pdf. Usar só uma referência G6C2W42. O pacote não redistribui os binários.

    python banco.py
    python controles.py
    python escala.py
    python vpu.py
    python conferir.py

O último comando funciona apenas com os CSV. percurso.csv registra 20 percursos, campos.csv e escritas.csv detalham sondas e gravações, escala.csv registra outros oito percursos e controles.csv contém 18 análises de um quadro. vpu.csv distingue o controle semA do ensaio com origem 1. Nos registros de tela, o prefixo A ou B seguido de swu ou vpu identifica o valor apresentado. Em escala.csv a sequência é SWU A/B, VPU A/B e foco A/B com dois campos por câmera. A coluna foco em percurso.csv guarda quatro posições do controlador, reutilizadas ao longo do assistente.

SHA-256

    ca92381c504c11322860f151a1ddfbeb1d4cf4003499e0a970d10087879bdc9a  CamAdjWz.dll
    0d46d354f050f8475ec1d3fabe2166937d50f000f84e04525ff8a30b46faa44c  CAMP_HP815_Ajuste_Optico_R03.pdf
