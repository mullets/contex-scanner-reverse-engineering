# Teste 27 do HP 815mfp • inicialização da câmera A

A origem zero é reproduzível na DLL original do SCANtest 02746. A rotina local de análise sai antes da chamada em 1001A863, mas o assistente continua. A passagem completa no scanner permanece em aberto. A R03 foi mantida sem alterações.

## Três valores diferentes

| Campo | Valor típico | Origem |
|---|---|---|
| perfil +158 | A = 0, B = 1 | Inicializado em 1001F6A1, seleção em 10011439 ou 100114C1 |
| registro +34 | A = 0, B = 10680 | Início do bloco no vetor por canal |
| registro +3C | A = 676, B = 11645 sem deslocamento | Início ativo no perfil modelado, escrito em 1001A116 |

Endereços e deslocamentos em hexadecimal. Amostras e códigos de resposta em decimal. O segundo registro está 4000 bytes depois do primeiro.

1. Os trechos 100038C9–1000397B e 100039CE–10003A04 constroem e ligam dispositivo, perfil, controlador, analisador e interface. 1000C22E–1000C27E vincula a tarefa de aquisição. 10003B30 inicia o processamento. Os acessores do dispositivo leem páginas simuladas de duas câmeras, geração 6, versão 1335, campo 50400 e 421 ppi. O firmware não foi executado.
2. A DLL aloca 302355 bytes, com capacidade de 100785 por canal. A leitura simulada entrega 64080 bytes RGB e comprimentos 32040, 32040, 0, 0 em quatro inteiros de 16 bits big-endian. A alocação não mede o tamanho de um pacote FireWire. O objeto de foco é criado sob demanda pelo código original com parâmetros padrão do INI. O emulador anterior fornecia o objeto pronto.
3. Em 10019B00 o laço começa por A mesmo quando B é selecionada. Após a reinicialização em -1, os caminhos de A zeram EDI em 10019DC3 e ESI em 1001A055 e escrevem a origem em 10019E9F e 1001A105. B começa após 32040 / 3 amostras. Mudar a seleção não desloca o início de A.
4. Em 1001A5AE–1001A5B3, ECX incorpora o início ativo, chegando tipicamente a 2378, e EAX recebe a origem. ECX passa nos limites. TEST EAX,EAX em 1001A5D6 deixa ZF ligado. A escrita de 4 no vetor auxiliar em ECX não altera os flags. JLE em 1001A5DC salta para 1001A89E. O caminho seguinte verificaria o limite superior e escreveria em EAX. Isso sugere uma verificação de limites. A intenção do fabricante é desconhecida.
5. O estado local 6 pode ser substituído por 7 após 1001DE20. O comando 13 chama 100061A0 e inclui outra decisão, ligada ao ajuste vertical. Não inferir rejeição da folha a partir do salto local.

## Controles e resultados

- inicio.csv reúne 112 execuções em dois modos com A ou B. Nas 76 da R03 houve 190 comparações. A série histórica usa deslocamento circular de uma amostra em B. A variante caudaB insere 30 amostras do dump 1523. Essa intervenção sintética não eliminou o zero. Nos controles de A, deslocamentos de -64, -1, +1 e +64 levaram o início ativo a 612, 675, 677 e 740, com origem fixa em zero.
- natural.csv elimina a seleção manual e o deslocamento de B. Foram 18 perfis R03 e uma referência HP. As 54 comparações da R03 e as três da referência tomaram o mesmo salto. Em ambos os arquivos rastreio lista origem A, início ativo A, origem B, início ativo B, EAX, ECX e máscara ZF. A coluna erro indica passagem em 1001A89E, sem significado global.
- ciclos.csv usa pilhas distintas e memória comum para interface e aquisição. Cada espera com comando pendente cede um quadro ao trabalhador. A execução começa na etapa 12 em 1000C4A0 e para em 1000C62E antes da próxima tela. Eventos registram comando, respostas A/B, estados A/B, byte +168 do perfil e próxima etapa. A referência HP e 13 dos 19 casos R03 selecionaram etapa 14. Os seis casos com desfoque de 0,120 mm selecionaram 13, assim como os quatro perfis dos dumps e dois controles uniformes. Nos controles uniformes a chamada em 1001A863 ocorreu mesmo sem padrão. Nenhuma dessas transições certifica a folha.
- fios.csv isola o comando 10 da etapa 14 em sessão separada, com A selecionada. Executa 1000E8A0–1000E8C2 e 1000EA40–1000EA6E, sem a espera física pelo sensor. Em 10005D93–10005DA7 basta o primeiro campo ser não negativo ou o segundo positivo. A resposta 20 ocorreu em 26 de 26 entradas, inclusive branco e preto com 10680 e 0. Não interpretar como detecção válida de fios. A coluna modo registra perfil +154, distinto do modo 3 do controlador.

## Reprodução

Executar Python 3 com Unicorn 2.1.4, NumPy, SciPy e PyMuPDF. Colocar ao lado dos scripts CamAdjWz.dll, G6C2W42_OpticalAdjustpattern.CON, SCANdump-1523.con, SCANdump-1527.con e CAMP_HP815_Ajuste_Optico_R03.pdf. Usar a referência HP como único arquivo iniciado por G6C2W42. Os binários não acompanham este estudo.

    python bateria_inicio.py
    python natural.py
    python ciclos.py
    python fios.py
    python verificar.py

A última verificação também funciona só com os CSV. As rotinas comparam a seção .text protegida para leitura e execução com o arquivo. Importações externas são resolvidas em memória por substitutos de sistema, MFC, alocação e aquisição. Não há mudança de instruções da DLL nem ajuste forçado do índice. O modelo extrai uma linha a 60 mm do PDF em 600, 1200 e 2400 dpi, aplica desfoque gaussiano e simula dois campos com canais iguais. Não reproduz a passagem física da folha, o aplicativo Windows completo, o driver ou a óptica real.

SHA-256

    ca92381c504c11322860f151a1ddfbeb1d4cf4003499e0a970d10087879bdc9a  CamAdjWz.dll
    aecb550bb1a0b2732168bbd38e8b3ff25b414bb19e14eb234a81df97e8646cf4  G6C2W42_OpticalAdjustpattern.CON
    0d46d354f050f8475ec1d3fabe2166937d50f000f84e04525ff8a30b46faa44c  CAMP_HP815_Ajuste_Optico_R03.pdf

Para comparar com o instrumento, registrar na mesma aquisição os comprimentos brutos, páginas consultadas, sinal do sensor, EAX e ECX em 1001A5DC e a etapa solicitada. Se o equipamento também tomar o salto e concluir o assistente, esse ramo não impede a conclusão. Evitar gravar calibração enquanto essa comparação estiver pendente.
