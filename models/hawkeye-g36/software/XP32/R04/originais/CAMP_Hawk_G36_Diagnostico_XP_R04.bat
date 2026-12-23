@echo off
setlocal
cd /d "%~dp0"
set "LOG=HAWK_G36_XP_DIAGNOSTICO.txt"
echo CAMP Hawk-Eye G36 HC68A - diagnostico somente leitura > "%LOG%"
echo Data: %date% %time% >> "%LOG%"
ver >> "%LOG%"
echo Arquitetura: %PROCESSOR_ARCHITECTURE% >> "%LOG%"
reg query "HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion" /v CSDVersion >> "%LOG%" 2>&1
echo --- USB G36 / G36+ --- >> "%LOG%"
reg query "HKLM\SYSTEM\CurrentControlSet\Enum\USB\Vid_0cef&Pid_0027" /s >> "%LOG%" 2>&1
reg query "HKLM\SYSTEM\CurrentControlSet\Enum\USB\Vid_0cef&Pid_0028" /s >> "%LOG%" 2>&1
echo --- IEEE 1394 / SBP2, registros historicos inclusive --- >> "%LOG%"
reg query "HKLM\SYSTEM\CurrentControlSet\Enum\SBP2" /s 2>&1 | findstr /i /l /c:"HC68A" /c:"Contex" >> "%LOG%"
reg query "HKLM\SYSTEM\CurrentControlSet\Enum\1394" /s 2>&1 | findstr /i /l /c:"HC68A" /c:"Contex" >> "%LOG%"
echo --- Dispositivos WMI, se WMIC disponivel --- >> "%LOG%"
if exist "%windir%\system32\wbem\wmic.exe" "%windir%\system32\wbem\wmic.exe" path Win32_PnPEntity get Name,PNPDeviceID,ConfigManagerErrorCode 2>&1 | findstr /i /l /c:"HC68A" /c:"0CEF" /c:"1394" /c:"Contex" >> "%LOG%"
echo --- Arquivos Contex --- >> "%LOG%"
for %%I in (SCANtst6.exe SCANtst6.ini Cam_Ajst.dll G6C1W36_OpticalAdjustpattern.CON G6_H_C2W42_OpticalAdjustpattern.CON SM.exe WS.exe ctx_ldr.dll) do (
 echo %%I >> "%LOG%"
 dir /a-d /s /b "%ProgramFiles%\Contex\%%I" >> "%LOG%" 2>&1
 dir /a-d /s /b "%CommonProgramFiles%\Contex\%%I" >> "%LOG%" 2>&1
)
echo --- VC71 e VC90 --- >> "%LOG%"
for %%I in (mfc71.dll msvcr71.dll msvcp71.dll) do dir /a-d "%windir%\System32\%%I" >> "%LOG%" 2>&1
dir /a-d /b "%windir%\WinSxS\Manifests\*vc90*.manifest" >> "%LOG%" 2>&1
echo.
echo Log criado: %LOG%
echo Pode conter numero de serie. Revise antes de enviar.
echo Nenhuma alteracao no driver, firmware ou scanner.
pause
endlocal
