@echo off
setlocal
cd /d "%~dp0"
echo CAMP - Hawk-Eye G36 / HC68A - Instalacao manual assistida
echo Desconecte o scanner antes de instalar. Execute como administrador.
echo Confirme que o Windows XP e 32 bits e que os hashes foram conferidos.
echo.
:menu
echo 1 - WIDEsystem 3.6.3
echo 2 - Scanner Maintenance 2.1
echo 3 - SCANtest 7.9.3 (primeira tentativa)
echo 4 - SCANtest 7.9.6 (alternativa, remova a anterior antes)
echo 0 - Sair
echo Firmware NAO e executado por este script.
set "choice="
set /p "choice=Opcao: "
if "%choice%"=="0" goto end
if "%choice%"=="1" goto wide
if "%choice%"=="2" goto maintenance
if "%choice%"=="3" goto test793
if "%choice%"=="4" goto test796
goto menu
:wide
set "exe=WIDEsystem363-26795.exe"
goto launch
:maintenance
set "exe=ScannerMaintenance21-3185.exe"
goto launch
:test793
set "exe=SCANtest793-33937.exe"
goto launch
:test796
set "exe=SCANtest796-44461.exe"
goto launch
:launch
if not exist "instaladores\%exe%" (
  echo Arquivo ausente: %exe%
  goto menu
)
echo Abrindo %exe% - siga o instalador. Reinicie quando solicitado.
start "" /wait "instaladores\%exe%"
set "rc=%errorlevel%"
echo %date% %time% %exe% exit_code=%rc%>>"instalacao.log"
echo Codigo informado pelo instalador: %rc%
echo Confira o resultado visual e reinicie se necessario.
goto menu
:end
endlocal
