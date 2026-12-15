#!/usr/bin/env bash
# Baixa o pacote do Contex Hawk-Eye G36 (HC68A) dos servidores oficiais da Contex.
# Não descompacta nem executa nada. Os arquivos baixados não vão para o git.
set -u
cd "$(dirname "$0")"
OUT=Pack_HawkEye_G36_Win7x64
mkdir -p "$OUT" && cp LEIA-ME.md "$OUT/LEIA-ME.md"
S3="https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles"
WP="https://contex.com/wp-content/uploads"
FALHAS=()
get() {
  mkdir -p "$OUT/$1"
  code=$(curl -sS -L --retry 3 -o "$OUT/$1/$2" -w '%{http_code}' "$3") || code="curl-erro"
  if [ "$code" != "200" ]; then rm -f "$OUT/$1/$2"; FALHAS+=("$1/$2 -> $code ($3)"); echo "FALHOU: $2 ($code)"; else echo "ok: $2"; fi
}
get 01_driver_WIDEsystem WIDEsystem391-38072.zip "$S3/software/widesystem/WIDEsystem391-38072.zip"
get 01_driver_WIDEsystem WIDEsystem385-33885.zip "$S3/software/widesystem/WIDEsystem385-33885.zip"
get 01_driver_WIDEsystem WIDEsystem370-27302.zip "$S3/software/widesystem/WIDEsystem370-27302.zip"
get 01_driver_WIDEsystem WIDEsystem363-26795_SOMENTE_32bits.exe "$S3/software/widesystem/WIDEsystem363-26795.exe"
get 02_firmware fw60079-1345.zip "$S3/Scanner/HD%20Ultra/fw60079-1345.zip"
get 02_firmware Instrucoes_firmware_G600.pdf "$WP/2018/06/G600-Installation-Instructions.pdf"
get 03_manutencao_calibracao ScannerMaintenance21-3185.zip "$S3/software/Scanner%20Maintenance/ScannerMaintenance21-3185.zip"
get 04_manuais Manual_operador_HC68A_ago2006.pdf "$WP/2018/06/Opguide_WFS_600-Ge-28feb_2007.pdf"
get 04_manuais Instrucoes_instalacao_WIDEsystem.pdf "$WP/2018/05/WIDEsystem-Installation-Instructions.pdf"
get 04_manuais Guia_tecnico_servico_serie_G600.pdf "$S3/Scanner/G600/FSGTSG1(1.3).pdf"
get 04_manuais Notas_WIDEsystem_3.9.1.pdf "$S3/software/widesystem/Release%20Notes/Version%203.9.1%20Build%2038072.pdf"
get 04_manuais Notas_WIDEsystem_3.7.0.pdf "$S3/software/widesystem/Release%20Notes/Version%203.7.0%20Build%2027302.pdf"
get 04_manuais Notas_WIDEsystem_3.6.3.pdf "$S3/software/widesystem/Release%20Notes/Version%203.6.3%20Build%2026795.pdf"
echo; echo "== Arquivos (bytes, SHA-256) =="
( cd "$OUT" && find . -type f ! -name LEIA-ME.md | sort | while read -r f; do
    h=$( (sha256sum "$f" 2>/dev/null || shasum -a 256 "$f") | cut -d' ' -f1)
    printf '%s  %s  %s\n' "$(wc -c <"$f" | tr -d ' ')" "$h" "$f"; done ) | tee "$OUT/SHA256.txt"
rm -f "$OUT.zip"; (command -v zip >/dev/null && zip -qr "$OUT.zip" "$OUT" && echo "Zip: $OUT.zip") || echo "zip não instalado: pasta pronta em $OUT/"
if [ ${#FALHAS[@]} -gt 0 ]; then echo; echo "== Falharam =="; printf '%s\n' "${FALHAS[@]}"; exit 1; fi
