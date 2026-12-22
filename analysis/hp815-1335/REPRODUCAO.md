# Reprodução isolada

Os scripts registram os caminhos usados no ensaio Linux com Python 3, Unicorn 2.1.4, NumPy, SciPy, PyMuPDF e GNU binutils. Use ambiente descartável sem hardware conectado. Os arquivos comerciais, drivers, dados de cor e a imagem de recuperação são entradas locais excluídas da publicação. Confirme os hashes em transporte/hashes.txt e bancada/modulos.csv. Não instale versões antigas sobre a estação.

- Em /tmp/sc coloque os módulos indicados pelo INI, SCANtst6.exe, SCANtst6.ini, ctx_scan_2000.dll, a referência G6C2W42_OpticalAdjustpattern.CON e os PDFs R01 e R03.
- Em /tmp/orig coloque SM.exe build 02747. Em /tmp/sc/clean coloque os scripts de transporte, a DLL CamAdjWz, a referência, R03, o firmware 6G_1335.fir e os dois arquivos CON do repositório com nomes SCANdump-1523.con e SCANdump-1527.con. Em drv coloque os arquivos listados nos hashes. Os scripts usam importação local de Unicorn ou instalação Python normal.
- A partir da pasta deste estudo, em cópia de trabalho, execute os comandos abaixo. Não use Python com -O, pois as verificações usam assert. Logs e tabelas gerados substituem os respectivos resultados na cópia de trabalho.

```bash
set -eu
D="$PWD"
mkdir -p output/HP815
cp provas/*.pdf output/HP815/
python bancada/modules.py
python bancada/chamadas.py
python bancada/sm.py > sm.log
python bancada/faixa.py > faixa.log
python bancada/stress.py > st.csv
python bancada/controles.py > controles.csv
python bancada/borda.py > borda.csv
(cd /tmp/sc && python "$D/bancada/opt.py") > opt.csv
cd /tmp/sc/clean
sha256sum -c hashes.txt
python fw.py
python mascaras.py
python limites.py
python pontos.py
python cauda.py
python ensaio.py
sha256sum -c hashes.txt
```

Os CSV do teste 11 usam ppi, cenário, decisão, contagens esquerda e direita, diferença vertical, dois ajustes, resíduo e flag de repetição. borda.csv acrescenta a política da borda depois do deslocamento. controles.csv e borda.csv terminam com eventos internos. Quando a linha inicial falha, os demais campos de medição estão ausentes. Os endereços de Stitch são relativos a 111E0000. As rotinas de aquisição, registro, interface e correção física são simuladas. Não há execução em Windows nem loop mecânico fechado. Os arquivos históricos são relatórios de rodadas independentes e incluem versões de software e condições diferentes. As conclusões atuais estão no README.
