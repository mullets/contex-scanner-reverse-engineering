@echo off
setlocal
cd /d "%~dp0"
set "LOG=HAWK_G36_DIAGNOSTICO.txt"
echo CAMP - Hawk-Eye G36 - somente leitura > "%LOG%"
echo Data/hora: %date% %time% >> "%LOG%"
ver >> "%LOG%"
echo Arquitetura: %PROCESSOR_ARCHITECTURE% >> "%LOG%"
echo. >> "%LOG%"
echo --- USB HC68A --- >> "%LOG%"
reg query "HKLM\SYSTEM\CurrentControlSet\Enum\USB\Vid_0cef&Pid_0027" /s >> "%LOG%" 2>&1
echo --- USB HC68A+ --- >> "%LOG%"
reg query "HKLM\SYSTEM\CurrentControlSet\Enum\USB\Vid_0cef&Pid_0028" /s >> "%LOG%" 2>&1
echo --- FireWire: chaves HC68A --- >> "%LOG%"
reg query "HKLM\SYSTEM\CurrentControlSet\Enum\SBP2" 2>&1 | findstr /i "HC68A" >> "%LOG%"
echo --- Arquivos CON, INI e executaveis Contex --- >> "%LOG%"
for %%I in (SCANtst6.exe SCANtst6.ini Cam_Ajst.dll G6C1W36_OpticalAdjustpattern.CON G6_H_C2W42_OpticalAdjustpattern.CON SM.exe WS.exe) do (
  echo %%I >> "%LOG%"
  dir /a-d /s /b "%ProgramFiles%\Contex\%%I" >> "%LOG%" 2>&1
)
echo --- DLLs VC71 no System32 --- >> "%LOG%"
for %%I in (mfc71.dll msvcr71.dll msvcp71.dll) do dir /a-d "%windir%\System32\%%I" >> "%LOG%" 2>&1
echo --- Manifestos VC90 WinSxS --- >> "%LOG%"
dir /a-d /b "%windir%\WinSxS\Manifests\*vc90*.manifest" >> "%LOG%" 2>&1
echo.
echo Coleta concluida. Revise %LOG% antes de compartilhar.
echo Pode conter o numero de serie do scanner.
echo Nenhum programa Contex foi aberto, nada foi alterado no scanner.
pause
endlocal
