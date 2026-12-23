"""Controles de interpretação dos diagnósticos. Usa dados sintéticos em RAM."""

from diagnostico import candidatos, comparar, relatorio, json, struct, confirmar


def bloco(nome, linhas, dados=b""):
    base = b"[" + nome + b"]\nDataPointer=%08d\n" + b"\n".join(linhas) + b"\n"
    return base % len(base % 0) + dados


def criar(dia=1, uid=b"MAQUINA_EXEMPLO", mudou=False):
    stats = (
        b"Scanner : HD Ultra i3650s (USB)\nSerialNumber : "
        + uid
        + b"\nHardware ID : ID_PRIVADO\n"
    )
    stats += (
        b"1 : Number of calibrations\n2/1-2026_12:00:00 : Time stamp of last calibration\n"
        if mudou
        else b"0 : Number of calibrations\n1/1-2026_12:00:00 : Time stamp of last calibration\n"
    )
    d = {b"Statistics.txt": stats, b"ErrorLog.txt": b"Error : 57-23\n", b"SM.log": b""}
    if mudou:
        d[b"ErrorLog.txt"] += b"Error : 55-999\n"
        d[b"SM.log"] = (
            "CAMPO_PRIVADO CAMP_R04B R220702.it8 lote 180119 TaskCalibrationColor VerifyColor".encode(
                "utf-16"
            )
        )
    for dpi, n in ((600, 5368), (1200, 10736)):
        for cinza in (False, True):
            for corrigido in (False, True):
                canais = 1 if cinza else 3
                s = n * canais
                nome = (
                    b"Oscil_"
                    + (b"" if corrigido else b"un")
                    + b"adjust_"
                    + (b"Gray_" if cinza else b"")
                    + str(dpi).encode()
                    + b".con"
                )
                linhas = [
                    b"ColorScanner=TRUE",
                    b"Color=" + (b"Gray" if cinza else b"Red:Green:Blue"),
                    b"Corrected=" + (b"TRUE" if corrigido else b"FALSE"),
                    b"Date=2026-01-0%d" % dia,
                    b"Time=15:00:00",
                    b"ProgramVersion=5.7.4",
                    b"ProgramBuild=Build 97539",
                    b"FirmwareBuild=57947",
                    b"Generation=9",
                    b"ScannerFamily=5",
                    b"CameraCount=5",
                    b"ScannerWidth(1/1200)=50400",
                    b"Width=%d" % (s * 5),
                ]
                linhas += [b"Camera%cPix=%d" % (c, s) for c in b"ABCDE"]
                pre = (dpi // 25) * canais
                dados = 5 * (
                    bytes([50]) * pre + bytes([49 if mudou else 50]) * (s - pre)
                )
                d[nome] = bloco(b"Oscilloscope", linhas, dados)
    return bloco(
        b"SCANdump", [k + b"=%d" % len(v) for k, v in d.items()], b"".join(d.values())
    )


a = criar()
b = criar(2, mudou=True)
r = relatorio([b, a])
q = r["registros"][1]
ex = json.dumps(r)
confirmar("PRIVADO" not in ex and "MAQUINA_EXEMPLO" not in ex)
confirmar(q["comparacao_com_anterior"]["delta"]["calibracoes"] == 1)
confirmar(q["comparacao_com_anterior"]["mudou_data_calibracao"])
confirmar(q["logs"]["mencoes_55"] == {"ErrorLog.txt": {"55-999": 1}})
confirmar(len(q["logs"]["marcadores"]["SM.log"]) == 5)
confirmar(
    r["resumo"]["escuro_compativel"] == 8 and r["resumo"]["branco_A_compativel"] == 4
)
for invalido in (criar(2, b"OUTRA"), b[:-1], a):
    try:
        relatorio([a, invalido])
    except ValueError:
        pass
    else:
        raise AssertionError("Controle negativo aceito")
resposta = b"\x00\x06" + 5 * struct.pack(">HH", 0, 24)
confirmar(candidatos(resposta, 5368, [bytes(72)] * 5) == [1, 1, 1])
confirmar(candidatos(resposta, 5368, [bytes([51]) * 72] * 5) == [1, 1, 0])
print("Controles sintéticos concluídos.")
