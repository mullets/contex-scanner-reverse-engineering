' FireWire a S100 para scanners Contex/HP (HP Designjet 815mfp) no Windows XP (e, experimental, no
' driver "Legacy" do Windows 7 de 32 bits). Nao altera o ohci1394.sys da Microsoft: cria uma copia
' ohci1394s.sys com 2 bytes trocados (+ checksum) e aponta o servico ohci1394 para ela.
' Uso (como Administrador):  cscript //nologo ohci_s100.vbs [conferir | desfazer]
' Detalhes: research/firewire-2026-12-08/17-sidspeed-ohci1394-xp.md
Option Explicit
Dim fso, sh, drv, orig, novo, modo, s, pos, n, i, tam, cs, csOff, pe
Set fso = CreateObject("Scripting.FileSystemObject")
Set sh = CreateObject("WScript.Shell")
drv = sh.ExpandEnvironmentStrings("%SystemRoot%") & "\system32\drivers\"
orig = drv & "ohci1394.sys": novo = drv & "ohci1394s.sys"
Const CHAVE = "HKLM\SYSTEM\CurrentControlSet\Services\ohci1394\ImagePath"
modo = "": If WScript.Arguments.Count > 0 Then modo = LCase(WScript.Arguments(0))

If modo = "desfazer" Then
  sh.RegWrite CHAVE, "system32\DRIVERS\ohci1394.sys", "REG_EXPAND_SZ"
  WScript.Echo "Servico ohci1394 de volta ao ohci1394.sys original. Reinicie o Windows."
  WScript.Quit 0
End If
If sh.ExpandEnvironmentStrings("%PROCESSOR_ARCHITECTURE%") <> "x86" Or _
   sh.ExpandEnvironmentStrings("%PROCESSOR_ARCHITEW6432%") <> "%PROCESSOR_ARCHITEW6432%" Then
  Falha "Windows de 64 bits: driver alterado nao carrega (assinatura obrigatoria). Nada foi feito."
End If
If Not fso.FileExists(orig) Then Falha "Nao achei " & orig & " (no Windows 7, escolha antes o driver '1394 OHCI Compliant Host Controller (Legacy)')."
WScript.Echo "ohci1394.sys versao " & fso.GetFileVersion(orig) & ", " & fso.GetFile(orig).Size & " bytes"

s = LerBytes(orig): tam = Len(s)
If tam <> fso.GetFile(orig).Size Then Falha "Leitura com tamanho errado."
If InStr(1, s, ChrW(83) & ChrW(0) & ChrW(105) & ChrW(0) & ChrW(100) & ChrW(0) & ChrW(83) & ChrW(0) & ChrW(112), 0) = 0 Then Falha "Este ohci1394.sys nao tem SidSpeed: versao nao suportada (Windows 2000?)."
' mov eax,0C00000h ... mov ebx,edx / and ebx,eax / cmp ebx,eax / jne +0E
pos = AcharUnico(s, Hx("8BDA23D83BD8750E"))
If pos = 0 Then
  If AcharUnico(s, Hx("8BDA23D83BD89090")) > 0 Then WScript.Echo "OK: este ohci1394.sys ja esta corrigido (S100). Nada a fazer.": WScript.Quit 0
  Falha "Trecho do SidSpeed nao encontrado (ou repetido): versao nao suportada. Nada foi alterado."
End If
If InStr(1, Mid(s, IIf(pos > 16, pos - 16, 1), 16), Hx("B80000C000"), 0) = 0 Then Falha "Contexto inesperado: versao nao suportada. Nada foi alterado."
WScript.Echo "Trecho do SidSpeed em 0x" & Hex(pos - 1 + 6)
If modo = "conferir" Then WScript.Echo "Versao suportada. Nada foi alterado.": WScript.Quit 0

s = Left(s, pos + 5) & ChrW(&H90) & ChrW(&H90) & Mid(s, pos + 8)
pe = B(s, &H3C) + 256 * B(s, &H3D) + 65536 * B(s, &H3E)
csOff = pe + &H58
cs = Checksum(s, csOff)
s = Left(s, csOff) & ChrW(cs And 255) & ChrW((cs \ 256) And 255) & ChrW((cs \ 65536) And 255) & ChrW((cs \ 16777216) And 255) & Mid(s, csOff + 5)

Dim bk
For Each bk In Array("C:\backup-815mfp-1", "C:\backup-815mfp-2")
  If Not fso.FolderExists(bk) Then fso.CreateFolder bk
  fso.CopyFile orig, bk & "\ohci1394.sys", True
Next
GravarBytes novo, s

' conferencia independente (FC /B): so o desvio e o checksum podem diferir
Dim tmp, txt, ln, cont, off
tmp = sh.ExpandEnvironmentStrings("%TEMP%") & "\fc815.txt"
sh.Run "%ComSpec% /c fc /b """ & orig & """ """ & novo & """ > """ & tmp & """", 0, True
txt = fso.OpenTextFile(tmp, 1).ReadAll: cont = 0
For Each ln In Split(Replace(txt, vbCr, ""), vbLf)
  ln = Trim(ln)
  If Len(ln) > 9 Then
    If Mid(ln, 9, 1) = ":" Then
      off = CLng("&H" & Left(ln, 8)): cont = cont + 1
      If Not (off = pos + 5 Or off = pos + 6 Or (off >= csOff And off <= csOff + 3)) Then Falha "Diferenca inesperada (" & ln & "); servico NAO foi alterado."
    End If
  End If
Next
If cont < 2 Or cont > 6 Or fso.GetFile(novo).Size <> tam Then Falha "Copia nao confere (" & cont & " diferencas); servico NAO foi alterado."
sh.RegWrite CHAVE, "system32\DRIVERS\ohci1394s.sys", "REG_EXPAND_SZ"
WScript.Echo "OK: ohci1394s.sys criado e servico apontado para ele. Agora rode sidspeed.vbs e reinicie."
WScript.Quit 0

Function B(x, o): B = AscW(Mid(x, o + 1, 1)): End Function
Function IIf(c, a, b2)
  If c Then
    IIf = a
  Else
    IIf = b2
  End If
End Function
Function Hx(h)
  Dim k: Hx = ""
  For k = 1 To Len(h) Step 2: Hx = Hx & ChrW(CLng("&H" & Mid(h, k, 2))): Next
End Function
Function AcharUnico(x, p)
  Dim a: a = InStr(1, x, p, 0)
  If a > 0 Then
    If InStr(a + 1, x, p, 0) > 0 Then a = 0
  End If
  AcharUnico = a
End Function
Function Checksum(x, co)
  Dim k, w, sum, L: L = Len(x): sum = 0
  For k = 0 To L - 1 Step 2
    If k < co Or k > co + 3 Then
      w = AscW(Mid(x, k + 1, 1))
      If k + 1 < L Then w = w + 256 * AscW(Mid(x, k + 2, 1))
      sum = sum + w
      sum = (sum And &HFFFF&) + (sum \ 65536)
    End If
  Next
  sum = (sum And &HFFFF&) + (sum \ 65536)
  Checksum = sum + L
End Function
Function LerBytes(p)
  Dim st: Set st = CreateObject("ADODB.Stream")
  st.Type = 2: st.Charset = "iso-8859-1": st.Open: st.LoadFromFile p
  LerBytes = st.ReadText: st.Close
End Function
Sub GravarBytes(p, x)
  Dim st: Set st = CreateObject("ADODB.Stream")
  st.Type = 2: st.Charset = "iso-8859-1": st.Open: st.WriteText x
  st.SaveToFile p, 2: st.Close
End Sub
Sub Falha(m)
  WScript.Echo "ERRO: " & m
  WScript.Quit 1
End Sub
