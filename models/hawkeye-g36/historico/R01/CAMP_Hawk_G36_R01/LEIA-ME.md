# CAMP — HAWK-EYE G36 HC68A | R01 | 22/12/2026

1. Leia HAWK-M01_Manual_e_Ensaios_R01.pdf e imprima primeiro a prova HAWK-P01 em A4, escala 100%.
2. Confira dimensões com régua rastreável e microscópio. As páginas G01, F01 e C01 são desenhos vetoriais em escala física real, mas **experimentais**, sem equivalência assegurada à folha Contex.
3. Em software/, os instaladores originais foram extraídos dos ZIP públicos (desde 24/dez/2026 eles ficam só em `models/hawkeye-g36/software/XP32/R04/instaladores/`; veja `software/instaladores/LEIA-ME.md`). Compare os SHA-256 de qa/HAWK_Instaladores_SHA256.csv em um computador moderno antes de executar. Não foram testados no XP real.
4. Copie software/ para XP de 32 bits, desconecte o scanner e execute INSTALAR_XP32.bat como administrador. Abra cada instalador explicitamente e reinicie quando solicitado. Use SCANtest 7.9.3 ou 7.9.6, não os dois ao mesmo tempo. Não altere a rede nem a segurança do sistema.
5. O firmware está em pasta separada **NÃO EXECUTAR**. O script jamais o abre.
6. C01 é somente um ensaio tonal, não utilizar no Scanner Maintenance. O alvo físico IT8 e sua referência medida não estão incluídos.
7. source/build.py regenera os PDFs e resultados matemáticos usando Python, ReportLab, NumPy, PyMuPDF e fontes DejaVu. Não é necessário executá-lo no Windows XP.

## URLs dos ZIP originais verificados

- https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/widesystem/WIDEsystem363-26795.zip
- https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/Scanner%20Maintenance/ScannerMaintenance21-3185.zip
- https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/SCANtest/SCANtest793-33937.zip
- https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/SCANtest/SCANtest796-44461.zip
- https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/Scanner/HD%20Ultra/fw60079-1345.zip

Os programas são da Contex A/S; mantidos inalterados e separados da autoria CAMP. Compatibilidade e licenças são as do fabricante. Testes efetuados: download, ZIP CRC, SHA-256, PE32/x86; não equivalem a teste funcional ou auditoria de segurança. A versão 7.9.3 coincide com o SHA-256 registrado historicamente para o executável assinado. O firmware não foi executado. A assinatura não foi validada criptograficamente no ambiente.
