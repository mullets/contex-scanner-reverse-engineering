' Grava SidSpeed (padrao 0 = S100) em todas as controladoras FireWire OHCI.
' Uso: cscript //nologo sidspeed.vbs [valor 0..3]
Option Explicit
Const HKLM = &H80000002
Dim reg, base, devs, d, insts, inst, svc, v, n, k
v = 0
If WScript.Arguments.Count > 0 Then v = CLng(WScript.Arguments(0))
Set reg = GetObject("winmgmts:{impersonationLevel=impersonate}!\\.\root\default:StdRegProv")
base = "SYSTEM\CurrentControlSet\Enum\PCI"
reg.EnumKey HKLM, base, devs
n = 0
If IsArray(devs) Then
  For Each d In devs
    reg.EnumKey HKLM, base & "\" & d, insts
    If IsArray(insts) Then
      For Each inst In insts
        svc = Empty
        reg.GetStringValue HKLM, base & "\" & d & "\" & inst, "Service", svc
        If LCase(svc & "") = "ohci1394" Then
          k = base & "\" & d & "\" & inst & "\Device Parameters"
          reg.CreateKey HKLM, k
          If reg.SetDWORDValue(HKLM, k, "SidSpeed", v) = 0 Then
            WScript.Echo "SidSpeed=" & v & " em " & d & "\" & inst
            n = n + 1
          Else
            WScript.Echo "ERRO ao gravar em " & d & "\" & inst & " (rode como Administrador)"
          End If
        End If
      Next
    End If
  Next
End If
If n = 0 Then WScript.Echo "Nenhuma controladora FireWire OHCI encontrada (instale o driver dela e rode de novo)."
